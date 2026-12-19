WITH monthly AS (
    SELECT b.branch, d.year, d.month,
           COUNT(*)      AS events,
           SUM(f.amount) AS revenue
    FROM fact_events f
    JOIN dim_branch b ON b.branch_key = f.branch_key
    JOIN dim_date   d ON d.date_key   = f.date_key
    GROUP BY b.branch, d.year, d.month
)
SELECT branch, year, month, events, revenue
FROM monthly
ORDER BY branch, year, month;