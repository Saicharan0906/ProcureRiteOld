-- module=PDSC template=PDSCGetTaskByProject method=GET source_type=json/collection items_per_page=25
-- captured 20260625T101939Z

--select Project_name,project_number,SUBSTR(task.start_date,1,instr(task.start_date,'T',1)-1)  task_start_date ,
--SUBSTR(task.end_date,1,instr(task.end_date,'T',1)-1)  task_end_date , Task.* from 
--RITE_PDSC_PJF_PROJECTS_ALL PRJ, RITE_PDSC_TASK_DETAILS Task
--WHERE prj.project_id = task.project_id
--and project_number = :P_PROJECT_NUMBER
--Order by to_number(task_number)

SELECT   project_name,
         project_number,
         substr(task.start_date, 1, instr(task.start_date, 'T', 1) -1) task_start_date,
         substr(task.end_date, 1, instr(task.end_date, 'T', 1) -1) task_end_date,
         task.*
FROM     rite_pdsc_pjf_projects_all prj,
         rite_pdsc_task_details task
WHERE    prj.project_id = task.project_id
AND      project_number = :P_PROJECT_NUMBER
AND PDSC_USER_ACCESS(
        :P_USERNAME,
        'BUSINESS UNIT',
        NULL,
		TO_CHAR(prj.ORG_ID)
    ) = 'YES'
ORDER BY to_number(task_number)
