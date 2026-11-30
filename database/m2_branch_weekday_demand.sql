SELECT
    ii.item_name,
    ii.unit,
	ii.branch_id,
    SUM(iu.quantity_used) AS total_quantity_used
FROM inventory_usage iu
JOIN inventory_items ii
    ON iu.inventory_item_id = ii.inventory_item_id
GROUP BY ii.branch_id, ii.item_name, ii.unit
ORDER BY ii.branch_id, total_quantity_used DESC;