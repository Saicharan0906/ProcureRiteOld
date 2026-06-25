-- module=PDSC template=PDSCDeliveryTrackerPO method=GET source_type=json/collection items_per_page=25
-- captured 20260625T101939Z

select distinct atp_po.po_number                                                                                                                 
from RITE_PDSC_ORACLE_PO_DETAILS oracle_po, RITE_PDSC_PLAN_DETAILS plan,
RITE_PDSC_EXECUTE_DETAILS execute, RITE_PDSC_PO_DETAILS atp_po
where plan.plan_id = execute.plan_id
and execute.execute_id = atp_po.execute_id
and atp_po.oracle_po_header_id =  oracle_po.po_header_id
and plan.project_number =:p_project_number
and oracle_po.po_number = NVL(oracle_po.po_number ,:p_po_number)
and plan.business_unit = nvl(plan.business_unit,:p_business_unit)
and atp_po.po_number is not null
