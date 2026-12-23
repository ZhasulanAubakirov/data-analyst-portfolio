-- Выручка по месяцам и рост к прошлому месяцу.
-- Декабрь 2011 не берём: в данных только первые 9 дней.
WITH monthly AS (
    SELECT
        strftime('%Y-%m', invoice_date) AS month,
        SUM(revenue)                    AS revenue,
        COUNT(DISTINCT invoice_no)      AS orders,
        COUNT(DISTINCT customer_id)     AS customers
    FROM sales
    WHERE invoice_date < '2011-12-01'
    GROUP BY month
)
SELECT
    month,
    ROUND(revenue)          AS revenue,
    orders,
    customers,
    ROUND(revenue / orders) AS avg_order,
    ROUND(100.0 * (revenue - LAG(revenue) OVER (ORDER BY month))
          / LAG(revenue) OVER (ORDER BY month), 1) AS growth_pct
FROM monthly
ORDER BY month;
