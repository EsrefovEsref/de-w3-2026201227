WITH scd2 AS (          -- hadisə anındakı filial (tarixi versiya)
    SELECT p.branch, SUM(f.amount) AS revenue
    FROM fact_events f
    JOIN dim_person p ON p.person_key = f.person_key
    GROUP BY p.branch
),
scd1 AS (               -- şəxsin CARİ filialı (köhnə versiyalar nəzərə alınmır)
    SELECT c.branch, SUM(f.amount) AS revenue
    FROM fact_events f
    JOIN dim_person p ON p.person_key = f.person_key
    JOIN dim_person c ON c.person_id = p.person_id AND c.is_current
    GROUP BY c.branch
)
SELECT COALESCE(a.branch, b.branch)      AS branch,
       a.revenue                         AS scd2_revenue,
       b.revenue                         AS scd1_revenue,
       b.revenue - a.revenue             AS diff
FROM scd2 a
FULL JOIN scd1 b ON a.branch = b.branch
ORDER BY branch;