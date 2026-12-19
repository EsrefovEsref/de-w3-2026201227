WITH monthly AS (
    SELECT b.branch, d.year, d.month,
           SUM(f.amount) AS revenue
    FROM fact_events f
    JOIN dim_branch b ON b.branch_key = f.branch_key
    JOIN dim_date   d ON d.date_key   = f.date_key
    GROUP BY b.branch, d.year, d.month
)
SELECT branch, year, month, revenue,
       LAG(revenue) OVER w AS prev_revenue,
       ROUND(100.0 * (revenue - LAG(revenue) OVER w)
             / NULLIF(LAG(revenue) OVER w, 0), 2) AS growth_pct
FROM monthly
WINDOW w AS (PARTITION BY branch ORDER BY year, month)
ORDER BY branch, year, month;