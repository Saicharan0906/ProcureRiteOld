-- module=PDSC template=PDSCItemDetails method=GET source_type=json/collection items_per_page=1000
-- captured 20260625T101939Z

--Select Distinct RPET.ITEM_NUMBER, RPET.DESCRIPTION , rite_get_total_onhand_qty(rpet.item_number) item_onHand ,RPET.attribute1 unit_of_measure
--from RITE_PDSC_EGP_ITEMS RPET, RITE_PDSC_INV_ORGS  RDIO
--where RPET.organization_id= RDIO.organization_id
--and RDIO.organization_name = NVL(RDIO.organization_name,:p_organization_name)
--order by RPET.ITEM_NUMBER

SELECT   DISTINCT rpet.item_number,
         rpet.description,
         rite_get_total_onhand_qty(rpet.item_number) item_onhand,
         rpet.attribute1 unit_of_measure
FROM     rite_pdsc_egp_items rpet,
         rite_pdsc_inv_orgs rdio
--        , PDSC_USER_ROLES pur
WHERE    rpet.organization_id = rdio.organization_id
AND      rdio.organization_name = NVL(rdio.organization_name, :p_organization_name)
--AND      rpet.organization_id=pur.ATTRIBUTE1
--AND      pur.username = :P_USERNAME
and pdsc_user_access(
	:P_USERNAME,
    'BUSINESS UNIT',
    null,
	TO_CHAR(rdio.BUSINESS_UNIT_ID)
	) = 'YES'
ORDER BY rpet.item_number
