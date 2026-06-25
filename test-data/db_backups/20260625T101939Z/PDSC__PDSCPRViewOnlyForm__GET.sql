-- module=PDSC template=PDSCPRViewOnlyForm method=GET source_type=json/collection items_per_page=25
-- captured 20260625T101939Z

select execute.execute_id, plan.project_number plan_project_number,plan.task_number plan_task_number, plan.task_name plan_task_name, plan.uom plan_uom, plan. buyer plan_buyer,oracle_req.* 
from RITE_PDSC_ORACLE_REQ_DETAILS oracle_req, RITE_PDSC_PLAN_DETAILS plan,
RITE_PDSC_EXECUTE_DETAILS execute, RITE_PDSC_REQ_DETAILS atp_req
where plan.plan_id = execute.plan_id
and execute.execute_id = atp_req.execute_id
and atp_req.ORACLE_REQUISITION_LINE_ID =  oracle_req.REQUISITION_LINE_ID
and plan.project_number =:p_project_number
and oracle_req.REQUISITION_NUMBER = NVL(:p_req_number,oracle_req.REQUISITION_NUMBER)
