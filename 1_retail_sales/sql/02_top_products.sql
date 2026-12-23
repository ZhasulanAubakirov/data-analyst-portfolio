-- 10 товаров с самой большой выручкой и их доля в общей выручке.
SELECT
    stock_code,
    MAX(description)       AS description,
    SUM(quantity)          AS sold,
    ROUND(SUM(revenue))    AS revenue,
    ROUND(100.0 * SUM(revenue) / (SELECT SUM(revenue) FROM sales), 2) AS share_pct
FROM sales
GROUP BY stock_code
ORDER BY revenue DESC
LIMIT 10;
