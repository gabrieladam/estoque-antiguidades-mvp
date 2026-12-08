import sys
from decimal import Decimal
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from estoque.dominio import ErroDeDominio, Estoque, Peca, valor_monetario  # noqa: E402


def estoque_com(**kw):
    dados = dict(codigo="AN-0142", descricao="Relogio de parede antigo",
                 custo=Decimal("120"), preco=Decimal("390"),
                 localizacao="Estante 3, caixa B", status="anunciado")
    dados.update(kw)
    e = Estoque()
    e.cadastrar(Peca(**dados))
    return e


def test_venda_registrada_da_baixa_e_calcula_margem():
    e = estoque_com()
    v = e.registrar_venda("AN-0142", "390", "62", "28")
    assert v.peca.status == "vendido"
    assert v.margem == Decimal("180")


def test_venda_bloqueada_para_peca_sem_localizacao():
    e = estoque_com(codigo="AN-0207", localizacao="")
    with pytest.raises(ErroDeDominio, match="nao localizada"):
        e.registrar_venda("AN-0207", "180", "34", "22")
    assert e.buscar("AN-0207")[0].status == "anunciado"


def test_venda_bloqueada_para_peca_ja_vendida():
    e = estoque_com()
    e.registrar_venda("AN-0142", "390", "62", "28")
    with pytest.raises(ErroDeDominio, match="ja foi vendida"):
        e.registrar_venda("AN-0142", "390", "62", "28")


def test_codigo_unico_no_cadastro():
    e = estoque_com()
    with pytest.raises(ErroDeDominio, match="Ja existe"):
        e.cadastrar(Peca("AN-0142", "Outra", Decimal("1"), Decimal("2")))


def test_busca_por_codigo_e_por_descricao():
    e = estoque_com()
    assert e.buscar("an-0142")
    assert e.buscar("relogio")
    assert e.buscar("inexistente") == []


def test_valores_negativos_sao_recusados():
    with pytest.raises(ErroDeDominio):
        Peca("AN-1", "x", Decimal("-1"), Decimal("2"))


@pytest.mark.parametrize("valor", ["abc", "NaN", "Infinity", "-5", ""])
def test_valor_monetario_recusa_entradas_invalidas(valor):
    with pytest.raises(ErroDeDominio, match="Valor invalido"):
        valor_monetario(valor, "taxa")


def test_valor_monetario_aceita_virgula_decimal():
    assert valor_monetario("62,50", "taxa") == Decimal("62.50")


def test_venda_com_valor_invalido_nao_da_baixa():
    e = estoque_com()
    with pytest.raises(ErroDeDominio):
        e.registrar_venda("AN-0142", "NaN", "62", "28")
    assert e.buscar("AN-0142")[0].status == "anunciado"
