"""Regras de dominio do Estoque de Antiguidades (RF01, RF02, RF04, RF05)."""
from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal, InvalidOperation

STATUS_VALIDOS = {"em_estoque", "anunciado", "vendido", "indisponivel"}
STATUS_VENDAVEIS = {"em_estoque", "anunciado"}


class ErroDeDominio(Exception):
    """Erro de regra de negocio, exibido ao usuario como alerta."""


def valor_monetario(valor, campo: str) -> Decimal:
    """Converte e valida um valor monetario vindo de formulario (RNF02).

    Recusa texto invalido, NaN, infinito e valores negativos, que o Decimal
    aceitaria sem erro.
    """
    try:
        numero = Decimal(str(valor).strip().replace(",", "."))
    except InvalidOperation:
        raise ErroDeDominio(f"Valor invalido em {campo}.") from None
    if not numero.is_finite() or numero < 0:
        raise ErroDeDominio(f"Valor invalido em {campo}.")
    return numero


@dataclass
class Peca:
    codigo: str
    descricao: str
    custo: Decimal
    preco: Decimal
    localizacao: str = ""
    anuncio: str = ""
    status: str = "em_estoque"

    def __post_init__(self):
        if not self.codigo.strip():
            raise ErroDeDominio("Informe o codigo da peca.")
        if self.custo < 0 or self.preco < 0:
            raise ErroDeDominio("Custo e preco nao podem ser negativos.")
        if self.status not in STATUS_VALIDOS:
            raise ErroDeDominio("Situacao invalida.")

    def validar_venda(self) -> None:
        """RF05: bloqueia a venda de peca vendida, indisponivel ou sem local."""
        if self.status == "vendido":
            raise ErroDeDominio("Esta peca ja foi vendida.")
        if self.status not in STATUS_VENDAVEIS:
            raise ErroDeDominio("Peca indisponivel para venda.")
        if not self.localizacao.strip():
            raise ErroDeDominio(
                "Peca nao localizada, verifique antes de enviar. Venda nao registrada.")


@dataclass
class Venda:
    peca: Peca
    preco_venda: Decimal
    taxa: Decimal
    frete: Decimal
    data: date = field(default_factory=date.today)

    @property
    def margem(self) -> Decimal:
        """Margem calculada, nao gravada: venda - custo - taxa - frete."""
        return self.preco_venda - self.peca.custo - self.taxa - self.frete


class Estoque:
    def __init__(self):
        self._pecas = {}

    def cadastrar(self, peca: Peca) -> None:
        if peca.codigo in self._pecas:
            raise ErroDeDominio("Ja existe uma peca com este codigo.")
        self._pecas[peca.codigo] = peca

    def buscar(self, termo: str):
        termo = termo.strip().lower()
        return [p for p in self._pecas.values()
                if termo == p.codigo.lower() or termo in p.descricao.lower()]

    def registrar_venda(self, codigo, preco_venda, taxa, frete) -> Venda:
        peca = self._pecas.get(codigo)
        if peca is None:
            raise ErroDeDominio("Peca nao encontrada, confira o codigo.")
        peca.validar_venda()
        venda = Venda(
            peca,
            valor_monetario(preco_venda, "preco de venda"),
            valor_monetario(taxa, "taxa"),
            valor_monetario(frete, "frete"),
        )
        peca.status = "vendido"
        return venda
