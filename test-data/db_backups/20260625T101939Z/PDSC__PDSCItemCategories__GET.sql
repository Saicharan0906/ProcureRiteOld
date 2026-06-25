-- module=PDSC template=PDSCItemCategories method=GET source_type=json/collection items_per_page=25
-- captured 20260625T101939Z

SELECT   DISTINCT item_number,
         category_code
FROM     rite_pdsc_egp_item_cat 
WHERE    item_number = :P_ITEM_NUMBER
AND      enabled_flag = 'Y'
UNION
SELECT   DISTINCT NULL item_number,
         category
FROM     rite_pdsc_purchasing_categories
WHERE    :P_ITEM_NUMBER IS NULL

--SELECT   DISTINCT rpei.item_number,
--         rpei.category_code
--FROM     rite_pdsc_egp_item_cat rpei,
--         PDSC_USER_ROLES pur
--WHERE    item_number = :P_ITEM_NUMBER
--AND      enabled_flag = 'Y'
--AND      rpei.ORGANIZATION_ID = pur.ATTRIBUTE1
--AND      pur.username = :P_USERNAME
--UNION
--SELECT   DISTINCT NULL item_number,
--         category
--FROM     rite_pdsc_purchasing_categories
--WHERE    :P_ITEM_NUMBER IS NULL
