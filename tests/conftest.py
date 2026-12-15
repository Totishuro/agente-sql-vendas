from __future__ import annotations

import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from agente_sql.dados import gerar

RAIZ = Path(__file__).resolve().parent.parent


@pytest.fixture(scope="session")
def banco(tmp_path_factory) -> Path:
    return gerar(tmp_path_factory.mktemp("db") / "vendas.db")


def bloco_texto(texto):
    return SimpleNamespace(type="text", text=texto)


def bloco_ferramenta(sql, id_="t1", objetivo="teste"):
    return SimpleNamespace(type="tool_use", id=id_, name="executar_sql", input={"sql": sql, "objetivo": objetivo})


def mensagem(blocos, stop):
    return SimpleNamespace(content=blocos, stop_reason=stop,
                           usage=SimpleNamespace(input_tokens=100, output_tokens=20))


class ClienteFalso:
    """Imita client.beta.messages.create devolvendo respostas roteirizadas."""

    def __init__(self, roteiro):
        self.roteiro = list(roteiro)
        self.chamadas = []
        self.beta = SimpleNamespace(messages=SimpleNamespace(create=self._create))

    def _create(self, **kw):
        self.chamadas.append(json.loads(json.dumps(kw, default=lambda o: o.__dict__)))
        return self.roteiro.pop(0)


class AgentePerfeito(ClienteFalso):
    """Para cada pergunta da avaliação, roda o SQL do gabarito e responde."""

    def __init__(self):
        super().__init__([])
        self.gabaritos = {p["pergunta"]: p for p in json.loads((RAIZ / "evals" / "perguntas.json").read_text("utf-8"))}

    def _create(self, **kw):
        msgs = kw["messages"]
        p = self.gabaritos[msgs[0]["content"]]
        if p.get("fora_do_escopo"):
            return mensagem([bloco_texto("Não é possível: o banco não tem custo dos produtos.")], "end_turn")
        if len(msgs) == 1:
            return mensagem([bloco_ferramenta(p["sql_gabarito"])], "tool_use")
        return mensagem([bloco_texto("Resposta com os números.")], "end_turn")
