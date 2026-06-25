-- module=PDSC template=PDSCProjectDetails method=GET source_type=json/collection items_per_page=50
-- captured 20260625T101939Z

SELECT rpppa.*, (rpppa.project_number || ' - ' || rpppa.project_name) project_display
FROM   RITE_PDSC_PJF_PROJECTS_ALL rpppa
WHERE  PDSC_USER_ACCESS(:P_USERNAME,'BUSINESS UNIT',NULL,TO_CHAR(rpppa.ORG_ID)) = 'YES'
AND ( :P_SEARCH IS NULL
   OR UPPER(rpppa.project_number) LIKE '%'||UPPER(:P_SEARCH)||'%'
   OR UPPER(rpppa.project_name)   LIKE '%'||UPPER(:P_SEARCH)||'%' )
ORDER BY project_name
