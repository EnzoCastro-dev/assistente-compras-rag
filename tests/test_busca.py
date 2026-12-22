import pytest

from assistente.busca import BuscaHibrida, tokenizar
from assistente.documentos import carregar_base, dividir_markdown
from avaliacao.avaliar import avaliar


@pytest.fixture(scope="module")
def busca():
    return BuscaHibrida(carregar_base())


def test_divide_por_secao_e_mantem_o_titulo():
    trechos = dividir_markdown("# Doc\n\n## A\ntexto a\n\n## Vazia\n\n## B\ntexto b\n", "doc")
    assert [(t.id, t.documento, t.secao) for t in trechos] == [("doc#1", "Doc", "A"), ("doc#3", "Doc", "B")]


def test_tokenizar_ignora_acentos_e_palavras_vazias():
    assert tokenizar("Qual a Cotação?") == ["cotac"]


def test_flexoes_da_mesma_palavra_se_encontram():
    assert tokenizar("aprova") == tokenizar("aprovação") == tokenizar("aprovados")


def test_acento_nao_muda_o_resultado(busca):
    com, sem = busca.buscar("cotações obrigatórias"), busca.buscar("cotacoes obrigatorias")
    assert [r.trecho.id for r in com] == [r.trecho.id for r in sem]


def test_consulta_sem_conteudo_nao_devolve_nada(busca):
    assert busca.buscar("o que de para") == []


def test_qualidade_minima_da_recuperacao():
    """Trava de regressão: mudar a busca não pode piorar a avaliação."""
    resultado = avaliar()
    assert resultado["acerto@4"] >= 0.9
    assert resultado["mrr"] >= 0.75
