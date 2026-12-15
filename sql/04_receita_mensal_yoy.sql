-- Receita faturada por mês e variação contra o mesmo mês do ano anterior (LAG).
WITH mensal AS (
    SELECT strftime('%Y-%m', p.data_pedido) AS mes,
           SUM(i.quantidade * i.preco_unitario) AS receita
    FROM pedidos p JOIN itens_pedido i ON i.pedido_id = p.id
    WHERE p.status = 'faturado'
    GROUP BY mes
)
SELECT mes,
       ROUND(receita, 2) AS receita,
       ROUND(LAG(receita, 12) OVER (ORDER BY mes), 2) AS receita_ano_anterior,
       ROUND(100.0 * (receita / LAG(receita, 12) OVER (ORDER BY mes) - 1), 1) AS variacao_yoy_pct
FROM mensal
ORDER BY mes;
