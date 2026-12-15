-- OTIF mensal: % de pedidos faturados entregues no prazo (on time) E completos (in full).
-- On time: última entrega até a data prometida. In full: quantidade entregue >= pedida.
WITH pedido_qtd AS (
    SELECT pedido_id, SUM(quantidade) AS qtd_pedida
    FROM itens_pedido GROUP BY pedido_id
),
pedido_entrega AS (
    SELECT pedido_id, SUM(quantidade_entregue) AS qtd_entregue, MAX(data_entrega) AS ultima_entrega
    FROM entregas GROUP BY pedido_id
),
base AS (
    SELECT strftime('%Y-%m', p.data_prometida) AS mes,
           (e.ultima_entrega <= p.data_prometida) AS on_time,
           (e.qtd_entregue >= q.qtd_pedida) AS in_full
    FROM pedidos p
    JOIN pedido_qtd q ON q.pedido_id = p.id
    JOIN pedido_entrega e ON e.pedido_id = p.id
    WHERE p.status = 'faturado'
)
SELECT mes,
       COUNT(*) AS pedidos,
       ROUND(100.0 * AVG(on_time), 1) AS on_time_pct,
       ROUND(100.0 * AVG(in_full), 1) AS in_full_pct,
       ROUND(100.0 * AVG(on_time AND in_full), 1) AS otif_pct
FROM base
GROUP BY mes
ORDER BY mes;
