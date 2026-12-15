"""Linha de comando: python -m agente_sql <comando>."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

BANCO_PADRAO = Path("dados/vendas.db")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="agente_sql", description="Agente text-to-SQL de vendas (dados sintéticos).")
    ap.add_argument("--banco", type=Path, default=BANCO_PADRAO, help="caminho do SQLite (padrão: dados/vendas.db)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    g = sub.add_parser("gerar", help="cria o banco sintético")
    g.add_argument("--semente", type=int, default=42)
    sub.add_parser("relatorio", help="roda as consultas de sql/ e imprime em Markdown")
    q = sub.add_parser("perguntar", help="faz uma pergunta ao agente (precisa de credencial da API)")
    q.add_argument("pergunta")
    q.add_argument("--mostrar-sql", action="store_true")
    a = sub.add_parser("avaliar", help="roda a avaliação e grava evals/resultado.json")
    a.add_argument("--saida", type=Path, default=Path("evals/resultado.json"))
    args = ap.parse_args(argv)

    if args.cmd == "gerar":
        from .dados import gerar
        print(f"Banco criado em {gerar(args.banco, semente=args.semente)}")
    elif args.cmd == "relatorio":
        from .relatorios import gerar_relatorio
        print(gerar_relatorio(args.banco))
    elif args.cmd == "perguntar":
        from .agente import perguntar
        r = perguntar(args.pergunta, args.banco)
        print(r.texto)
        if args.mostrar_sql:
            for i, p in enumerate(r.passos, 1):
                print(f"\n-- passo {i} ({'ok' if p.ok else 'erro'}): {p.objetivo}\n{p.sql}")
        print(f"\n[{len(r.passos)} consultas, {r.tokens_entrada + r.tokens_saida} tokens]", file=sys.stderr)
    elif args.cmd == "avaliar":
        from .avaliacao import avaliar
        res = avaliar(args.banco)
        args.saida.parent.mkdir(parents=True, exist_ok=True)
        args.saida.write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
        for c in res["casos"]:
            print(f"{'OK ' if c['passou'] else 'ERRO'}  {c['id']:<22} {c['passos']} consultas  {c['tokens']} tokens")
        print(f"\nAcerto: {res['acertos']}/{res['total']} ({res['taxa_acerto']}%)  tokens: {res['tokens_total']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
