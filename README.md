# agente-sql-vendas

Agente que responde perguntas de vendas em português escrevendo SQL. Ele consulta o banco só para leitura e responde com os números e com o SQL que rodou.

Fiz porque em vendas a pergunta chega pronta ("qual transportadora mais derruba o OTIF?", "quanto da carteira já está atrasada?"), mas a resposta depende de alguém que saiba SQL e conheça a regra de negócio.

Os dados são fictícios: uma distribuidora inventada de componentes industriais, com 120 clientes, 60 produtos e 4.000 pedidos gerados por código.

## Como funciona

1. `dados.py` gera o banco SQLite. Mesma semente, mesmo banco, para os testes e a avaliação baterem sempre.
2. O agente recebe o esquema e as regras de negócio (o que é receita, o que é OTIF, qual é a data de "hoje").
3. Ele chama a ferramenta `executar_sql` quantas vezes precisar. Se o SQL der erro, a mensagem volta para ele corrigir.
4. A resposta final traz os números e, com `--mostrar-sql`, cada consulta que ele rodou.

A ideia principal: a segurança fica no banco, não no prompt. O arquivo abre em modo somente leitura, o SQLite só autoriza leitura, roda uma instrução por vez e corta em 200 linhas e 5 segundos. Pode o modelo escrever `DELETE` que não passa.

Em `sql/` estão as consultas de referência que eu usaria num painel: OTIF por mês e por transportadora, curva ABC de clientes, receita contra o ano anterior, aging da carteira e mix por região.

## Rodando

```bash
git clone https://github.com/Totishuro/agente-sql-vendas.git
cd agente-sql-vendas
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e .[dev]

python -m agente_sql gerar        # cria dados/vendas.db
python -m agente_sql relatorio    # roda as consultas de sql/, sem IA
```

O relatório mostra, por exemplo, que a NortLog entrega só 14,3% dos pedidos no prazo e completos, contra 65,4% da RodoSul. Exemplo completo em [`docs/exemplo-relatorio.md`](docs/exemplo-relatorio.md).

Para usar o agente: `ant auth login` (ou `ANTHROPIC_API_KEY`) e depois

```bash
python -m agente_sql perguntar "Quanto vale a carteira em aberto atrasada?" --mostrar-sql
```

O modelo pode ser trocado com a variável `AGENTE_SQL_MODELO`.

## Avaliação

`evals/perguntas.json` tem 11 perguntas com o SQL de gabarito. Uma delas pede margem de lucro, que não existe no banco: o certo é o agente dizer que não dá para responder.

```bash
python -m agente_sql avaliar    # grava evals/resultado.json com acerto, tokens e consultas por pergunta
```

Conta como acerto quando os valores do gabarito aparecem no último resultado que o agente consultou (ordem e colunas a mais não importam, número com 0,5% de tolerância).

## Testes

```bash
python -m pytest -q
```

São 26 testes e nenhum chama a API: a trava de leitura, o banco, as consultas, o loop do agente (com um cliente falso) e a própria avaliação.

## Próximos passos

- Rodar no Postgres (as consultas já usam CTE e função de janela)
- Expor como servidor MCP para outros agentes usarem
- Painel com acerto e custo da avaliação ao longo do tempo

Leonardo Alves · Belo Horizonte · Licença MIT
