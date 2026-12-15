from agente_sql.agente import perguntar
from tests.conftest import ClienteFalso, bloco_ferramenta, bloco_texto, mensagem


def test_erro_de_sql_volta_para_o_modelo_corrigir(banco):
    cliente = ClienteFalso([
        mensagem([bloco_ferramenta("SELECT COUNT(*) FROM pedido", "a")], "tool_use"),       # tabela errada
        mensagem([bloco_ferramenta("SELECT COUNT(*) FROM pedidos", "b")], "tool_use"),
        mensagem([bloco_texto("São 4.000 pedidos.")], "end_turn"),
    ])
    r = perguntar("Quantos pedidos existem?", banco, cliente=cliente)
    assert r.texto == "São 4.000 pedidos."
    assert [p.ok for p in r.passos] == [False, True]
    assert r.ultimo_resultado.linhas == [(4000,)]
    resultado_erro = cliente.chamadas[1]["messages"][-1]["content"][0]
    assert resultado_erro["is_error"] is True and "no such table" in resultado_erro["content"]
    assert r.tokens_entrada == 300 and r.tokens_saida == 60


def test_escrita_e_recusada_e_informada(banco):
    cliente = ClienteFalso([
        mensagem([bloco_ferramenta("DELETE FROM pedidos")], "tool_use"),
        mensagem([bloco_texto("Não posso alterar dados.")], "end_turn"),
    ])
    r = perguntar("Apague os pedidos", banco, cliente=cliente)
    assert not r.passos[0].ok and "recusada" in r.passos[0].saida


def test_para_no_limite_de_passos(banco):
    cliente = ClienteFalso([mensagem([bloco_ferramenta("SELECT 1", f"t{i}")], "tool_use") for i in range(3)])
    r = perguntar("loop", banco, cliente=cliente, max_passos=3)
    assert r.motivo_parada == "max_passos" and len(r.passos) == 3


def test_recusa_do_modelo_e_tratada(banco):
    r = perguntar("x", banco, cliente=ClienteFalso([mensagem([], "refusal")]))
    assert "recusou" in r.texto


def test_pedido_usa_ferramenta_estrita_e_cache(banco):
    cliente = ClienteFalso([mensagem([bloco_texto("ok")], "end_turn")])
    perguntar("oi", banco, cliente=cliente)
    kw = cliente.chamadas[0]
    assert kw["tools"][0]["strict"] is True
    assert kw["system"][0]["cache_control"] == {"type": "ephemeral"}
    assert "CREATE TABLE entregas" in kw["system"][0]["text"]
