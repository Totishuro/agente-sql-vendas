"""Agente text-to-SQL: pergunta em português -> SQL somente leitura -> resposta com números.

Loop de ferramentas escrito à mão (sem framework) para ter controle de:
- limite de passos e de linhas;
- registro de cada SQL executado (trilha de auditoria);
- erro de SQL devolvido ao modelo para ele corrigir sozinho.
"""

from __future__ import annotations

import os
import sqlite3
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from .banco import ConsultaRecusada, Resultado, conectar, descrever_esquema, executar

MODELO_PADRAO = os.environ.get("AGENTE_SQL_MODELO", "claude-sonnet-5-5")
MAX_PASSOS = 8

FERRAMENTA_SQL = {
    "name": "executar_sql",
    "description": (
        "Executa UMA consulta SQLite somente leitura (SELECT ou WITH ... SELECT) no banco de vendas "
        "e devolve até 200 linhas como texto separado por |. Use para obter qualquer número da resposta. "
        "Se der erro, a mensagem volta para você corrigir a consulta."
    ),
    "input_schema": {
        "type": "object",
        "properties": {
            "sql": {"type": "string", "description": "Uma única consulta SQLite de leitura."},
            "objetivo": {"type": "string", "description": "Em poucas palavras, o que esta consulta mede."},
        },
        "required": ["sql", "objetivo"],
        "additionalProperties": False,
    },
    "strict": True,
}

INSTRUCOES = """Você é um analista de dados de vendas de uma distribuidora de componentes industriais (dados fictícios).
Responda perguntas de negócio em português usando a ferramenta executar_sql no banco SQLite abaixo.

Regras:
- Todo número da resposta tem que vir de uma consulta que você executou. Não estime.
- Receita = SUM(quantidade * preco_unitario) dos itens de pedidos com status 'faturado', salvo pedido diferente.
- OTIF de um pedido faturado = última entrega <= data_prometida E quantidade entregue >= quantidade pedida.
- "Hoje" nos dados é 2026-11-30. Datas estão em texto ISO (AAAA-MM-DD); use strftime/julianday.
- Se a pergunta for ambígua, escolha a leitura mais comum, diga qual escolheu em uma frase e siga.
- Se a pergunta não puder ser respondida com estas tabelas, diga isso e não invente.
- Resposta final: 1 a 4 frases com os números principais (formato brasileiro, ex.: R$ 1,2 mi; 45,3%).

Esquema:
{esquema}
"""


@dataclass
class Passo:
    sql: str
    objetivo: str
    ok: bool
    saida: str
    resultado: Resultado | None = None


@dataclass
class Resposta:
    texto: str
    passos: list[Passo] = field(default_factory=list)
    tokens_entrada: int = 0
    tokens_saida: int = 0
    motivo_parada: str = ""

    @property
    def ultimo_resultado(self) -> Resultado | None:
        for p in reversed(self.passos):
            if p.ok and p.resultado is not None:
                return p.resultado
        return None


def _cliente():
    import anthropic  # importado aqui para os testes e o relatório rodarem sem a SDK

    return anthropic.Anthropic()


def _rodar_ferramenta(con: sqlite3.Connection, entrada: dict[str, Any]) -> Passo:
    sql = str(entrada.get("sql", ""))
    objetivo = str(entrada.get("objetivo", ""))
    try:
        r = executar(con, sql)
        return Passo(sql, objetivo, True, r.como_texto(), r)
    except ConsultaRecusada as e:
        return Passo(sql, objetivo, False, f"Consulta recusada: {e}")
    except sqlite3.Error as e:
        return Passo(sql, objetivo, False, f"Erro do SQLite: {e}")


def perguntar(pergunta: str, banco: str | Path, cliente=None, modelo: str = MODELO_PADRAO,
              max_passos: int = MAX_PASSOS) -> Resposta:
    """Responde `pergunta` consultando `banco`. `cliente` pode ser trocado por um falso nos testes."""
    cliente = cliente or _cliente()
    con = conectar(banco)
    sistema = [{
        "type": "text",
        "text": INSTRUCOES.format(esquema=descrever_esquema(con)),
        "cache_control": {"type": "ephemeral"},  # esquema e regras se repetem a cada passo
    }]
    mensagens: list[dict[str, Any]] = [{"role": "user", "content": pergunta}]
    resp = Resposta(texto="")
    try:
        for _ in range(max_passos):
            msg = cliente.beta.messages.create(
                model=modelo,
                max_tokens=16000,
                system=sistema,
                tools=[FERRAMENTA_SQL],
                messages=mensagens,
                output_config={"effort": "medium"},
                # Se o modelo recusar por engano, a API tenta outro modelo sozinha.
                betas=["server-side-fallback-2026-07-01"],
                fallbacks="default",
            )
            uso = getattr(msg, "usage", None)
            if uso is not None:
                resp.tokens_entrada += getattr(uso, "input_tokens", 0) or 0
                resp.tokens_saida += getattr(uso, "output_tokens", 0) or 0
            resp.motivo_parada = msg.stop_reason or ""

            if msg.stop_reason == "refusal":
                resp.texto = "O modelo recusou esta pergunta."
                return resp
            if msg.stop_reason == "max_tokens":
                resp.texto = "A resposta passou do limite de tamanho. Tente uma pergunta mais específica."
                return resp

            chamadas = [b for b in msg.content if b.type == "tool_use"]
            if msg.stop_reason != "tool_use" or not chamadas:
                resp.texto = "\n".join(b.text for b in msg.content if b.type == "text").strip()
                return resp

            mensagens.append({"role": "assistant", "content": msg.content})
            resultados = []
            for chamada in chamadas:
                if chamada.name != FERRAMENTA_SQL["name"] or not isinstance(chamada.input, dict):
                    passo = Passo("", "", False, f"Ferramenta desconhecida: {chamada.name}")
                else:
                    passo = _rodar_ferramenta(con, chamada.input)
                resp.passos.append(passo)
                resultados.append({
                    "type": "tool_result",
                    "tool_use_id": chamada.id,
                    "content": passo.saida,
                    **({} if passo.ok else {"is_error": True}),
                })
            mensagens.append({"role": "user", "content": resultados})

        resp.texto = f"Parei depois de {max_passos} passos sem chegar a uma resposta."
        resp.motivo_parada = "max_passos"
        return resp
    finally:
        con.close()
