SELECT i.item_id, i.title, i.category, i.price
FROM dim_item i
LEFT JOIN fact_events f ON f.item_key = i.item_key
WHERE f.item_key IS NULL
ORDER BY i.item_id;