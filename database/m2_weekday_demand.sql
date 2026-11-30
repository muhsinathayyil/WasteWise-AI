WITH daily_sales AS (
    SELECT
        DATE(o.order_datetime) AS sales_date,
        o.branch_id,
        STRFTIME('%w', o.order_datetime) AS weekday_number,
        SUM(oi.quantity) AS total_units_sold
    FROM orders o
    JOIN order_items oi
        ON o.order_id = oi.order_id
    GROUP BY DATE(o.order_datetime), o.branch_id
)
SELECT
    branch_id,
    weekday_number,
    ROUND(AVG(total_units_sold), 2) AS avg_daily_sales
FROM daily_sales
GROUP BY branch_id, weekday_number
ORDER BY branch_id, avg_daily_sales DESC;