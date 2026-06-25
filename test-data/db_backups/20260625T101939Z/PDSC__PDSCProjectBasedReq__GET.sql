-- module=PDSC template=PDSCProjectBasedReq method=GET source_type=json/collection items_per_page=25
-- captured 20260625T101939Z

select  distinct atp_req.REQUISITION_NUMBER from RITE_PDSC_ORACLE_REQ_DETAILS oracle_req, RITE_PDSC_PLAN_DETAILS plan,
RITE_PDSC_EXECUTE_DETAILS execute, RITE_PDSC_REQ_DETAILS atp_req
where plan.plan_id = execute.plan_id
and execute.execute_id = atp_req.execute_id
and atp_req.ORACLE_REQUISITION_LINE_ID =  oracle_req.REQUISITION_LINE_ID
and plan.project_number =:p_project_number
--and plan.business_unit = nvl(plan.business_unit,:p_business_unit)
and atp_req.REQUISITION_NUMBER  is not null
