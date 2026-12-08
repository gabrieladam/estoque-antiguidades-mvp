"""Regras de dominio do Estoque de Antiguidades (RF01, RF02, RF04, RF05)."""
from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal

STATUS_VALIDOS = {"em_estoque", "anunciado", "vendido", "indisponivel"}
STATUS_VENDAVEIS = {"em_estoque", "anunciado"}


class ErroDeDominio(Exception):
    """Erro de regra de negocio, exibido ao usuario como alerta."""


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
        if peca.status == "vendido":
            raise ErroDeDominio("Esta peca ja foi vendida.")
        if peca.status not in STATUS_VENDAVEIS:
            raise ErroDeDominio("Peca indisponivel para venda.")
        if not peca.localizacao.strip():
            raise ErroDeDominio(
                "Peca nao localizada, verifique antes de enviar. Venda nao registrada.")
        venda = Venda(peca, Decimal(preco_venda), Decimal(taxa), Decimal(frete))
        peca.status = "vendido"
        return venda
