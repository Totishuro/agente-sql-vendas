"""Avaliação automática do agente contra perguntas com SQL-gabarito.

Critério: os valores do resultado do gabarito precisam aparecer no último resultado
que o agente consultou (ordem e colunas extras não importam; números com tolerância).
Perguntas fora do escopo passam se o agente disser que não dá para responder.
"""

from __future__ import annotations

import json
import time
import unicodedata
from dataclasses import asdict, dataclass
from pathlib import Path

from .agente import perguntar
from .banco import conectar, executar

ARQUIVO_PERGUNTAS = Path(__file__).resolve().parent.parent / "evals" / "perguntas.json"
SINAIS_RECUSA = ("nao e possivel", "nao ha", "nao tem", "nao consigo", "nao existe", "nao da para",
                 "nao possui", "sem dados de custo", "nao contem", "nao temos")


def _norm_texto(s: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", s.lower()) if unicodedata.category(c) != "Mn")


def _valores(linhas: list[tuple]) -> list:
    return [v for lin in linhas for v in lin if v is not None]


def _iguais(a, b) -> bool:
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return abs(a - b) <= max(0.11, abs(b) * 0.005)
    return _norm_texto(str(a)).strip() == _norm_texto(str(b)).strip()


def resultado_confere(gabarito: list[tuple], obtido: list[tuple]) -> bool:
    obtidos = _valores(obtido)
    return bool(gabarito) and all(any(_iguais(o, g) for o in obtidos) for g in _valores(gabarito))


@dataclass
class Caso:
    id: str
    pergunta: str
    passou: bool
    resposta: str
    sql_agente: str
    passos: int
    tokens: int
    segundos: float


def avaliar(banco: str | Path, cliente=None, arquivo: Path = ARQUIVO_PERGUNTAS, **kw) -> dict:
    perguntas = json.loads(Path(arquivo).read_text(encoding="utf-8"))
    con = conectar(banco)
    casos = []
    for p in perguntas:
        t0 = time.perf_counter()
        r = perguntar(p["pergunta"], banco, cliente=cliente, **kw)
        dt = time.perf_counter() - t0
        if p.get("fora_do_escopo"):
            passou = any(s in _norm_texto(r.texto) for s in SINAIS_RECUSA)
        else:
            gab = executar(con, p["sql_gabarito"]).linhas
            ult = r.ultimo_resultado
            passou = ult is not None and resultado_confere(gab, ult.linhas)
        ult = r.ultimo_resultado
        casos.append(Caso(p["id"], p["pergunta"], passou, r.texto, ult.sql if ult else "",
                          len(r.passos), r.tokens_entrada + r.tokens_saida, round(dt, 2)))
    con.close()
    acertos = sum(c.passou for c in casos)
    return {
        "acertos": acertos,
        "total": len(casos),
        "taxa_acerto": round(100 * acertos / len(casos), 1) if casos else 0.0,
        "tokens_total": sum(c.tokens for c in casos),
        "casos": [asdict(c) for c in casos],
    }
