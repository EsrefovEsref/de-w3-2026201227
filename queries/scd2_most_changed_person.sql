-- Ən çox versiyası (dəyişikliyi) olan şəxsin bütün SCD2 versiyaları
WITH version_counts AS (
    SELECT person_id, COUNT(*) AS versions
    FROM dim_person
    GROUP BY person_id
),
top_person AS (
    SELECT person_id
    FROM version_counts
    ORDER BY versions DESC, person_id
    LIMIT 1
)
SELECT p.person_key, p.person_id, p.name, p.branch, p.plan,
       p.valid_from, p.valid_to, p.is_current
FROM dim_person p
JOIN top_person t ON t.person_id = p.person_id
ORDER BY p.valid_from;