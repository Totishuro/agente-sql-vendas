import hashlib

from agente_sql.banco import conectar, executar
from agente_sql.dados import gerar
from agente_sql.relatorios import PASTA_SQL, gerar_relatorio


def _assinatura(caminho):
    con = conectar(caminho)
    linhas = executar(con, "SELECT id, cliente_id, data_pedido, status FROM pedidos WHERE id <= 150").linhas
    return hashlib.sha256(repr(linhas).encode()).hexdigest()


def test_mesma_semente_mesmo_banco(tmp_path):
    a = gerar(tmp_path / "a.db", semente=7)
    b = gerar(tmp_path / "b.db", semente=7)
    c = gerar(tmp_path / "c.db", semente=8)
    assert _assinatura(a) == _assinatura(b) != _assinatura(c)


def test_dados_sao_ficticios(banco):
    con = conectar(banco)
    nomes = [n for (n,) in executar(con, "SELECT nome FROM clientes").linhas]
    assert nomes and all(n.endswith("(fictícia)") for n in nomes)


def test_todas_as_consultas_rodam(banco):
    con = conectar(banco)
    arquivos = sorted(PASTA_SQL.glob("*.sql"))
    assert len(arquivos) >= 6
    for arq in arquivos:
        assert executar(con, arq.read_text("utf-8")).linhas, arq.name


def test_otif_entre_0_e_100(banco):
    r = executar(conectar(banco), (PASTA_SQL / "01_otif_mensal.sql").read_text("utf-8"))
    i = r.colunas.index("otif_pct")
    assert all(0 <= lin[i] <= 100 for lin in r.linhas)


def test_relatorio_markdown(banco):
    md = gerar_relatorio(banco)
    assert md.startswith("# Relatório de vendas") and md.count("\n## ") >= 6
