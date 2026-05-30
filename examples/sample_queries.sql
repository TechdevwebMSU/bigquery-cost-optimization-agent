-- Bad Query 1: SELECT * + DATE() + ORDER BY without LIMIT
SELECT *
FROM sales s
JOIN customers c
ON s.customer_id = c.customer_id
WHERE DATE(s.sales_date) = '2026-05-28'
ORDER BY s.sales_amount DESC;

-- Better Query
SELECT
    s.customer_id,
    c.customer_name,
    s.sales_amount,
    s.sales_date
FROM sales s
JOIN customers c
ON s.customer_id = c.customer_id
WHERE s.sales_date >= '2026-05-28'
AND s.sales_date < '2026-05-29'
ORDER BY s.sales_amount DESC
LIMIT 100;
