WITH item_month AS (
    SELECT d.year, d.month, i.title,
           COUNT(*) AS events
    FROM fact_events f
    JOIN dim_item i ON i.item_key = f.item_key
    JOIN dim_date d ON d.date_key = f.date_key
    GROUP BY d.year, d.month, i.title
),
ranked AS (
    SELECT *,
           RANK() OVER (PARTITION BY year, month ORDER BY events DESC) AS rk
    FROM item_month
)
SELECT year, month, rk, title, events
FROM ranked
WHERE rk <= 3
ORDER BY year, month, rk, title;