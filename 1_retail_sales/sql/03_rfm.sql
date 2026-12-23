-- RFM: делим клиентов на группы по трём признакам.
-- R (recency)   - сколько дней прошло с последней покупки
-- F (frequency) - сколько было заказов
-- M (monetary)  - сколько денег принёс клиент
WITH customers AS (
    SELECT
        customer_id,
        CAST(julianday('2011-12-10') - julianday(date(MAX(invoice_date))) AS INTEGER) AS recency,
        COUNT(DISTINCT invoice_no) AS frequency,
        SUM(revenue)               AS monetary
    FROM sales
    GROUP BY customer_id
)
SELECT
    customer_id,
    recency,
    frequency,
    ROUND(monetary, 2) AS monetary,
    CASE
        WHEN recency <= 60 AND frequency >= 5 THEN 'Лучшие'
        WHEN recency <= 60 AND frequency >= 2 THEN 'Активные'
        WHEN recency <= 60                    THEN 'Новые'
        WHEN frequency >= 5                   THEN 'Уходят (были частыми)'
        WHEN recency <= 180                   THEN 'Остывают'
        ELSE 'Потерянные'
    END AS segment
FROM customers
ORDER BY monetary DESC;
