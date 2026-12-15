import sqlite3

import pytest

from agente_sql.banco import MAX_LINHAS, ConsultaRecusada, conectar, descrever_esquema, executar


@pytest.mark.parametrize("sql", [
    "DELETE FROM pedidos",
    "UPDATE produtos SET preco_lista = 0",
    "DROP TABLE clientes",
    "INSERT INTO clientes VALUES (999, 'x', 'y', 'MG', 'Sudeste')",
    "PRAGMA table_info(clientes)",
    "ATTACH DATABASE ':memory:' AS x",
    "SELECT 1; DROP TABLE clientes",
    "WITH x AS (SELECT 1) DELETE FROM pedidos",
    "",
])
def test_recusa_tudo_que_nao_e_leitura(banco, sql):
    con = conectar(banco)
    with pytest.raises(ConsultaRecusada):
        executar(con, sql)
    assert con.execute("SELECT COUNT(*) FROM clientes").fetchone()[0] == 120


def test_aceita_cte_janela_e_comentarios(banco):
    con = conectar(banco)
    r = executar(con, """
        -- comentário com ; e aspas ' soltas
        WITH r AS (SELECT regiao, COUNT(*) n FROM clientes GROUP BY regiao)
        SELECT regiao, n, RANK() OVER (ORDER BY n DESC) FROM r WHERE regiao <> 'a;b';
    """)
    assert r.colunas[:2] == ["regiao", "n"] and len(r.linhas) == 5


def test_limita_linhas(banco):
    r = executar(conectar(banco), "SELECT * FROM itens_pedido")
    assert len(r.linhas) == MAX_LINHAS and r.truncado
    assert "cortado" in r.como_texto()


def test_arquivo_aberto_somente_leitura(banco):
    con = conectar(banco)
    con.set_authorizer(None)  # mesmo sem a trava do authorizer, o modo ro barra a escrita
    with pytest.raises(sqlite3.OperationalError):
        con.execute("DELETE FROM pedidos")


def test_consulta_lenta_e_interrompida(banco):
    con = conectar(banco)
    with pytest.raises(ConsultaRecusada, match="interrompida"):
        executar(con, "SELECT COUNT(*) FROM itens_pedido a, itens_pedido b, itens_pedido c", tempo_max_s=0.2)


def test_esquema_tem_comentarios_de_negocio(banco):
    esq = descrever_esquema(conectar(banco))
    assert "CREATE TABLE pedidos" in esq and "data de entrega combinada" in esq
