# Relatório de vendas (dados sintéticos)

## 01_otif_mensal

OTIF mensal: % de pedidos faturados entregues no prazo (on time) E completos (in full).

| mes | pedidos | on_time_pct | in_full_pct | otif_pct |
|---|---|---|---|---|
| 2025-01 | 76 | 46.1 | 100.0 | 46.1 |
| 2025-02 | 134 | 42.5 | 94.8 | 41.0 |
| 2025-03 | 140 | 40.7 | 99.3 | 40.7 |
| 2025-04 | 158 | 44.9 | 99.4 | 44.9 |
| 2025-05 | 149 | 39.6 | 98.7 | 38.9 |
| 2025-06 | 164 | 48.2 | 98.8 | 47.0 |
| 2025-07 | 158 | 38.6 | 98.1 | 38.0 |
| 2025-08 | 209 | 47.4 | 99.0 | 46.9 |
| 2025-09 | 186 | 45.2 | 98.4 | 44.6 |
| 2025-10 | 192 | 42.7 | 98.4 | 42.7 |
| 2025-11 | 176 | 41.5 | 100.0 | 41.5 |
| 2025-12 | 161 | 32.9 | 96.9 | 32.9 |
| 2026-01 | 171 | 46.2 | 100.0 | 46.2 |
| 2026-02 | 143 | 44.8 | 97.9 | 43.4 |
| 2026-03 | 142 | 44.4 | 99.3 | 43.7 |

_9 linhas a mais não mostradas._

## 02_otif_transportadora

OTIF e atraso médio por transportadora: quem mais derruba o indicador.

| transportadora | pedidos | otif_pct | atraso_medio_dias |
|---|---|---|---|
| NortLog | 934 | 14.3 | 4.0 |
| TransCerrado | 915 | 35.6 | 1.9 |
| ExpressoLeste | 926 | 54.6 | 0.4 |
| RodoSul | 928 | 65.4 | -0.6 |

## 03_curva_abc_clientes

Curva ABC de clientes pela receita faturada (funções de janela).

| posicao | nome | regiao | receita | pct_acumulado | classe |
|---|---|---|---|---|---|
| 1 | Serra Saneamento 93 Ltda (fictícia) | Sul | 17399497.87 | 14.2 | A |
| 2 | Estrela Saneamento Ltda (fictícia) | Centro-Oeste | 8449336.92 | 21.1 | A |
| 3 | Norte Mineração Ltda (fictícia) | Sul | 6756785.95 | 26.6 | A |
| 4 | Quartzo Saneamento Ltda (fictícia) | Sudeste | 5882260.21 | 31.4 | A |
| 5 | Horizonte Engenharia Ltda (fictícia) | Nordeste | 4350715.17 | 34.9 | A |
| 6 | Serra Mineração 98 Ltda (fictícia) | Sudeste | 3990642.22 | 38.1 | A |
| 7 | Delta Montagens Ltda (fictícia) | Sul | 3380351.83 | 40.9 | A |
| 8 | Lume Construtora Ltda (fictícia) | Sudeste | 3279985.13 | 43.6 | A |
| 9 | Fênix Montagens Ltda (fictícia) | Centro-Oeste | 2998338.7 | 46.0 | A |
| 10 | Granito Construtora Ltda (fictícia) | Nordeste | 2683859.59 | 48.2 | A |
| 11 | Estrela Indústria Ltda (fictícia) | Norte | 2395430.65 | 50.2 | A |
| 12 | Norte Mineração 29 Ltda (fictícia) | Norte | 1976804.24 | 51.8 | A |
| 13 | Boreal Saneamento 10 Ltda (fictícia) | Sudeste | 1805594.11 | 53.2 | A |
| 14 | Ipê Mineração Ltda (fictícia) | Sul | 1723781.46 | 54.6 | A |
| 15 | Rota Montagens Ltda (fictícia) | Sudeste | 1601466.82 | 55.9 | A |

_105 linhas a mais não mostradas._

## 04_receita_mensal_yoy

Receita faturada por mês e variação contra o mesmo mês do ano anterior (LAG).

| mes | receita | receita_ano_anterior | variacao_yoy_pct |
|---|---|---|---|
| 2025-01 | 4856661.56 |  |  |
| 2025-02 | 4108801.75 |  |  |
| 2025-03 | 4994967.74 |  |  |
| 2025-04 | 5939149.13 |  |  |
| 2025-05 | 5756317.25 |  |  |
| 2025-06 | 4326640.52 |  |  |
| 2025-07 | 6875204.59 |  |  |
| 2025-08 | 6670619.96 |  |  |
| 2025-09 | 6017160.48 |  |  |
| 2025-10 | 6177347.75 |  |  |
| 2025-11 | 5551404.67 |  |  |
| 2025-12 | 6193519.6 |  |  |
| 2026-01 | 5090582.97 | 4856661.56 | 4.8 |
| 2026-02 | 3967261.46 | 4108801.75 | -3.4 |
| 2026-03 | 5354611.24 | 4994967.74 | 7.2 |

_8 linhas a mais não mostradas._

## 05_carteira_aberta_aging

Carteira em aberto por faixa de atraso em relação à data prometida (aging).

| faixa | pedidos | valor |
|---|---|---|
| 1. no prazo | 76 | 2540915.35 |
| 2. 1 a 7 dias | 36 | 1227022.57 |
| 3. 8 a 30 dias | 8 | 322883.41 |

## 06_mix_familia_regiao

Participação de cada família de produto na receita de cada região.

| regiao | familia | receita | pct_da_regiao |
|---|---|---|---|
| Centro-Oeste | Válvulas | 9247049.86 | 46.6 |
| Centro-Oeste | Motores | 5355314.6 | 27.0 |
| Centro-Oeste | Rolamentos | 2826575.4 | 14.2 |
| Centro-Oeste | Conexões | 1659643.46 | 8.4 |
| Centro-Oeste | Vedações | 773494.08 | 3.9 |
| Nordeste | Válvulas | 5877033.3 | 46.2 |
| Nordeste | Motores | 3394214.6 | 26.7 |
| Nordeste | Rolamentos | 2005772.12 | 15.8 |
| Nordeste | Conexões | 989973.57 | 7.8 |
| Nordeste | Vedações | 449602.63 | 3.5 |
| Norte | Válvulas | 4834130.99 | 46.0 |
| Norte | Motores | 2964555.79 | 28.2 |
| Norte | Rolamentos | 1562399.32 | 14.9 |
| Norte | Conexões | 744159.53 | 7.1 |
| Norte | Vedações | 396065.8 | 3.8 |

_10 linhas a mais não mostradas._
