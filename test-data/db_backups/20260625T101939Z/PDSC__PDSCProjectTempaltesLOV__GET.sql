-- module=PDSC template=PDSCProjectTempaltesLOV method=GET source_type=json/collection items_per_page=25
-- captured 20260625T101939Z

select * from RITE_PDSC_PJF_PROJECTS_ALL
where attribute2 = 'Y'
order by project_name
