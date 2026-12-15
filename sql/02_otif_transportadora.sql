-- OTIF e atraso médio por transportadora: quem mais derruba o indicador.
WITH pedido_qtd AS (
    SELECT pedido_id, SUM(quantidade) AS qtd_pedida FROM itens_pedido GROUP BY pedido_id
),
pedido_entrega AS (
    SELECT pedido_id, MIN(transportadora) AS transportadora,
           SUM(quantidade_entregue) AS qtd_entregue, MAX(data_entrega) AS ultima_entrega
    FROM entregas GROUP BY pedido_id
)
SELECT e.transportadora,
       COUNT(*) AS pedidos,
       ROUND(100.0 * AVG(e.ultima_entrega <= p.data_prometida AND e.qtd_entregue >= q.qtd_pedida), 1) AS otif_pct,
       ROUND(AVG(julianday(e.ultima_entrega) - julianday(p.data_prometida)), 1) AS atraso_medio_dias
FROM pedidos p
JOIN pedido_qtd q ON q.pedido_id = p.id
JOIN pedido_entrega e ON e.pedido_id = p.id
WHERE p.status = 'faturado'
GROUP BY e.transportadora
ORDER BY otif_pct;
