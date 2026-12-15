"""Acesso ao banco com trava de somente leitura.

Três camadas, para que um SQL errado (ou malicioso) do modelo não altere nada:
1. o arquivo é aberto em modo `ro` (o SQLite recusa qualquer escrita);
2. um *authorizer* só libera leitura (SELECT, leitura de colunas e funções);
3. uma única instrução por chamada, com limite de linhas e de tempo.
"""

from __future__ import annotations

import sqlite3
import time
from dataclasses import dataclass, field
from pathlib import Path

MAX_LINHAS = 200
TEMPO_MAX_S = 5.0

_PERMITIDAS = {
    sqlite3.SQLITE_SELECT,
    sqlite3.SQLITE_READ,
    sqlite3.SQLITE_FUNCTION,
    getattr(sqlite3, "SQLITE_RECURSIVE", 33),  # CTE recursiva
}


class ConsultaRecusada(ValueError):
    """O SQL não é uma leitura simples e foi barrado antes de rodar."""


@dataclass
class Resultado:
    colunas: list[str]
    linhas: list[tuple]
    truncado: bool = False
    sql: str = ""
    ms: float = 0.0
    extras: dict = field(default_factory=dict)

    def como_texto(self, max_linhas: int = 50) -> str:
        """Tabela compacta para devolver ao modelo (separada por |)."""
        cab = " | ".join(self.colunas)
        corpo = "\n".join(" | ".join("" if v is None else str(v) for v in lin) for lin in self.linhas[:max_linhas])
        aviso = ""
        if self.truncado or len(self.linhas) > max_linhas:
            aviso = f"\n(... resultado cortado; {len(self.linhas)} linhas lidas, limite {MAX_LINHAS})"
        return f"{cab}\n{corpo}{aviso}" if self.linhas else f"{cab}\n(sem linhas)"


def _autorizar(acao, *_args):
    return sqlite3.SQLITE_OK if acao in _PERMITIDAS else sqlite3.SQLITE_DENY


def conectar(caminho: str | Path) -> sqlite3.Connection:
    caminho = Path(caminho)
    if not caminho.exists():
        raise FileNotFoundError(f"Banco não encontrado: {caminho}. Rode `python -m agente_sql gerar` antes.")
    con = sqlite3.connect(f"file:{caminho.as_posix()}?mode=ro", uri=True, check_same_thread=False)
    con.set_authorizer(_autorizar)
    return con


def _sem_comentarios(sql: str) -> tuple[str, bool]:
    """Remove comentários fora de aspas e diz se há ';' fora de aspas no meio do texto."""
    saida, i, aspas, tem_ponto_virgula = [], 0, None, False
    while i < len(sql):
        ch = sql[i]
        if aspas:
            saida.append(ch)
            if ch == aspas:
                aspas = None
            i += 1
        elif ch in ("'", '"'):
            aspas = ch
            saida.append(ch)
            i += 1
        elif sql.startswith("--", i):
            fim = sql.find("\n", i)
            i = len(sql) if fim == -1 else fim
        elif sql.startswith("/*", i):
            fim = sql.find("*/", i + 2)
            i = len(sql) if fim == -1 else fim + 2
        else:
            if ch == ";":
                tem_ponto_virgula = True
            saida.append(ch)
            i += 1
    return "".join(saida), tem_ponto_virgula


def _uma_instrucao(sql: str) -> str:
    limpo, _ = _sem_comentarios(sql)
    limpo = limpo.strip().rstrip(";").strip()
    if not limpo:
        raise ConsultaRecusada("SQL vazio.")
    if _sem_comentarios(limpo)[1]:
        raise ConsultaRecusada("Só uma instrução por vez.")
    if not sqlite3.complete_statement(limpo + ";"):
        raise ConsultaRecusada("SQL incompleto.")
    inicio = limpo.split(None, 1)[0].lower()
    if inicio not in ("select", "with"):
        raise ConsultaRecusada("Só consultas SELECT ou WITH ... SELECT.")
    return limpo


def executar(con: sqlite3.Connection, sql: str, max_linhas: int = MAX_LINHAS,
             tempo_max_s: float = TEMPO_MAX_S) -> Resultado:
    """Roda uma consulta de leitura. Levanta ConsultaRecusada ou sqlite3.Error."""
    limpo = _uma_instrucao(sql)
    prazo = time.monotonic() + tempo_max_s
    con.set_progress_handler(lambda: 1 if time.monotonic() > prazo else 0, 10_000)
    t0 = time.perf_counter()
    try:
        cur = con.execute(limpo)
        linhas = cur.fetchmany(max_linhas + 1)
    except sqlite3.DatabaseError as e:
        if "not authorized" in str(e):
            raise ConsultaRecusada("Operação não permitida: o banco é somente leitura.") from e
        if "interrupted" in str(e):
            raise ConsultaRecusada(f"Consulta passou de {tempo_max_s:.0f}s e foi interrompida.") from e
        raise
    finally:
        con.set_progress_handler(None, 0)
    colunas = [d[0] for d in cur.description or []]
    truncado = len(linhas) > max_linhas
    return Resultado(colunas, [tuple(l) for l in linhas[:max_linhas]], truncado, limpo,
                     (time.perf_counter() - t0) * 1000)


def descrever_esquema(con: sqlite3.Connection) -> str:
    """Esquema com os comentários do CREATE TABLE: é o contexto que o modelo recebe."""
    linhas = con.execute(
        "SELECT sql FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY rowid"
    ).fetchall()
    return "\n\n".join(l[0].strip() + ";" for l in linhas)
