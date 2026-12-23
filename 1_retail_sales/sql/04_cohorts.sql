-- Когорты: какая доля клиентов возвращается через 1, 2, 3... месяца
-- после первой покупки.
WITH first_buy AS (
    SELECT customer_id, MIN(invoice_date) AS first_date
    FROM sales
    GROUP BY customer_id
),
activity AS (
    SELECT DISTINCT
        s.customer_id,
        strftime('%Y-%m', f.first_date) AS cohort,
        (strftime('%Y', s.invoice_date) - strftime('%Y', f.first_date)) * 12
          + strftime('%m', s.invoice_date) - strftime('%m', f.first_date) AS month_number
    FROM sales s
    JOIN first_buy f ON f.customer_id = s.customer_id
    WHERE s.invoice_date < '2011-12-01'
)
SELECT
    cohort,
    month_number,
    COUNT(*) AS customers,
    ROUND(100.0 * COUNT(*)
          / FIRST_VALUE(COUNT(*)) OVER (PARTITION BY cohort ORDER BY month_number), 1) AS retention_pct
FROM activity
GROUP BY cohort, month_number
ORDER BY cohort, month_number;
