-- module=PDSC template=PDSCItemOnHand method=GET source_type=json/collection items_per_page=25
-- captured 20260625T101939Z

SELECT item_number ,organization_name,onhand_subinventory, SUM(total_onhand_qty) total_onhand_qty
    FROM RITE_PDSC_ITEM_ONHAND
    WHERE item_number = :p_item_number
        AND organization_name = :p_inventory_org_name
    GROUP BY item_number ,organization_name,onhand_subinventory
    order by item_number ,organization_name,onhand_subinventory
