-- module=PDSC template=PDSCSubInventories method=GET source_type=json/collection items_per_page=25
-- captured 20260625T101939Z

select distinct SECONDARY_INVENTORY_NAME from rite_pdsc_inv_subinventories subinv, RITE_PDSC_INV_ORGS invorg
where subinv.organization_id = invorg.organization_id
and upper(invorg.organization_name) =upper( :p_organization_name)
order by SECONDARY_INVENTORY_NAME
