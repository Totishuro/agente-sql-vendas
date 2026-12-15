"""Roda as consultas de `sql/` e monta um relatório em Markdown."""

from __future__ import annotations

from pathlib import Path

from .banco import Resultado, conectar, executar

PASTA_SQL = Path(__file__).resolve().parent.parent / "sql"


def _titulo(arquivo: Path) -> str:
    primeira = arquivo.read_text(encoding="utf-8").splitlines()[0]
    return primeira.lstrip("- ").strip()


def tabela_md(r: Resultado, max_linhas: int = 15) -> str:
    cab = "| " + " | ".join(r.colunas) + " |\n|" + "---|" * len(r.colunas)
    corpo = "\n".join("| " + " | ".join("" if v is None else str(v) for v in lin) + " |"
                      for lin in r.linhas[:max_linhas])
    resto = f"\n\n_{len(r.linhas) - max_linhas} linhas a mais não mostradas._" if len(r.linhas) > max_linhas else ""
    return f"{cab}\n{corpo}{resto}"


def gerar_relatorio(banco: str | Path, pasta_sql: Path = PASTA_SQL) -> str:
    con = conectar(banco)
    partes = ["# Relatório de vendas (dados sintéticos)\n"]
    for arq in sorted(pasta_sql.glob("*.sql")):
        r = executar(con, arq.read_text(encoding="utf-8"))
        partes.append(f"## {arq.stem}\n\n{_titulo(arq)}\n\n{tabela_md(r)}\n")
    con.close()
    return "\n".join(partes)
