-- Curva ABC de clientes pela receita faturada (funções de janela).
-- A = até 80% da receita acumulada, B = até 95%, C = o resto.
WITH receita AS (
    SELECT c.id, c.nome, c.regiao,
           SUM(i.quantidade * i.preco_unitario) AS receita
    FROM pedidos p
    JOIN itens_pedido i ON i.pedido_id = p.id
    JOIN clientes c ON c.id = p.cliente_id
    WHERE p.status = 'faturado'
    GROUP BY c.id
),
acumulada AS (
    SELECT *,
           SUM(receita) OVER (ORDER BY receita DESC ROWS UNBOUNDED PRECEDING)
             / SUM(receita) OVER () AS pct_acumulado,
           RANK() OVER (ORDER BY receita DESC) AS posicao
    FROM receita
)
SELECT posicao, nome, regiao,
       ROUND(receita, 2) AS receita,
       ROUND(100 * pct_acumulado, 1) AS pct_acumulado,
       CASE WHEN pct_acumulado <= 0.80 THEN 'A'
            WHEN pct_acumulado <= 0.95 THEN 'B'
            ELSE 'C' END AS classe
FROM acumulada
ORDER BY posicao;
