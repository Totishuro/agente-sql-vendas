-- Carteira em aberto por faixa de atraso em relação à data prometida (aging).
-- "Hoje" fixo em 2026-11-30 para o resultado ser reproduzível.
WITH aberta AS (
    SELECT p.id, p.data_prometida,
           julianday('2026-11-30') - julianday(p.data_prometida) AS dias_atraso,
           SUM(i.quantidade * i.preco_unitario) AS valor
    FROM pedidos p JOIN itens_pedido i ON i.pedido_id = p.id
    WHERE p.status = 'aberto'
    GROUP BY p.id
)
SELECT CASE WHEN dias_atraso <= 0 THEN '1. no prazo'
            WHEN dias_atraso <= 7 THEN '2. 1 a 7 dias'
            WHEN dias_atraso <= 30 THEN '3. 8 a 30 dias'
            ELSE '4. mais de 30 dias' END AS faixa,
       COUNT(*) AS pedidos,
       ROUND(SUM(valor), 2) AS valor
FROM aberta
GROUP BY faixa
ORDER BY faixa;
