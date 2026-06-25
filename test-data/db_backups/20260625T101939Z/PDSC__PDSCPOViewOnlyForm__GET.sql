-- module=PDSC template=PDSCPOViewOnlyForm method=GET source_type=json/collection items_per_page=500
-- captured 20260625T101939Z

select execute.execute_id, plan.project_number plan_project_number,plan.task_number plan_task_number, plan.task_name plan_task_name, plan.uom plan_uom, plan.buyer plan_buyer ,
atp_po.requisition_number atp_requisition_number,
oracle_po.*
from RITE_PDSC_ORACLE_PO_DETAILS oracle_po, RITE_PDSC_PLAN_DETAILS plan,
RITE_PDSC_EXECUTE_DETAILS execute, RITE_PDSC_PO_DETAILS atp_po
where plan.plan_id = execute.plan_id
and execute.execute_id = atp_po.execute_id
and atp_po.po_number =  oracle_po.po_number
and plan.project_number =:p_project_number
and oracle_po.po_number = NVL(:p_po_number,oracle_po.po_number)
