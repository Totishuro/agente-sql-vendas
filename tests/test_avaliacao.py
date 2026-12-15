from agente_sql.avaliacao import avaliar, resultado_confere
from tests.conftest import AgentePerfeito


def test_agente_perfeito_acerta_tudo(banco):
    res = avaliar(banco, cliente=AgentePerfeito())
    falhas = [c["id"] for c in res["casos"] if not c["passou"]]
    assert falhas == [] and res["total"] >= 10


def test_comparacao_tolera_arredondamento_e_colunas_extras():
    assert resultado_confere([(1234.56,)], [("Total", 1234.6)])
    assert resultado_confere([("NortLog",)], [("nortlog", 14.3), ("RodoSul", 65.4)])
    assert not resultado_confere([(100.0,)], [(90.0,)])
    assert not resultado_confere([(1,)], [])
