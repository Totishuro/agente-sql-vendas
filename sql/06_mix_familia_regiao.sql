-- Participação de cada família de produto na receita de cada região.
WITH r AS (
    SELECT c.regiao, pr.familia, SUM(i.quantidade * i.preco_unitario) AS receita
    FROM pedidos p
    JOIN clientes c ON c.id = p.cliente_id
    JOIN itens_pedido i ON i.pedido_id = p.id
    JOIN produtos pr ON pr.id = i.produto_id
    WHERE p.status = 'faturado'
    GROUP BY c.regiao, pr.familia
)
SELECT regiao, familia,
       ROUND(receita, 2) AS receita,
       ROUND(100.0 * receita / SUM(receita) OVER (PARTITION BY regiao), 1) AS pct_da_regiao
FROM r
ORDER BY regiao, receita DESC;
