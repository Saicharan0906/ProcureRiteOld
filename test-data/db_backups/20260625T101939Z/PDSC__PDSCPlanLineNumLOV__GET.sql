-- module=PDSC template=PDSCPlanLineNumLOV method=GET source_type=json/collection items_per_page=25
-- captured 20260625T101939Z

select distinct  line_number from rite_pdsc_plan_details_audit
where project_number = :p_project_number
