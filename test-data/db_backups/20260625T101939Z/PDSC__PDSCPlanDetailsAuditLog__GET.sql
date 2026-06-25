-- module=PDSC template=PDSCPlanDetailsAuditLog method=GET source_type=json/collection items_per_page=25
-- captured 20260625T101939Z

select * from  rite_pdsc_plan_details_audit
where project_number = :p_project_number
and line_number = NVL(:p_plan_line_num,line_number)


/*

select distinct
rppda.*  
from 
    rite_pdsc_plan_details_audit rppda,
    RITE_PDSC_PJF_PROJECTS_ALL rpppa
where 1=1
AND EXISTS (
           SELECT 1
           FROM   PDSC_USER_ROLES pur
           WHERE  pur.ATTRIBUTE1 = rpppa.ORG_ID
           AND    pur.USERNAME = :P_USERNAME
           AND    pur.SECURITY_CONTEXT = 'BUSINESS UNIT'
           )
and rpppa.PROJECT_ID = rppda.PROJECT_ID
and rppda.project_number = :p_project_number
and rppda.line_number = NVL(:p_plan_line_num,line_number) */
