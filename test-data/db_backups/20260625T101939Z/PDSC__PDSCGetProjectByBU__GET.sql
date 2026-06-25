-- module=PDSC template=PDSCGetProjectByBU method=GET source_type=json/collection items_per_page=25
-- captured 20260625T101939Z

SELECT   org.organization_name,
         bu_name,
         prj.*
FROM     rite_pdsc_pjf_projects_all prj,
         rite_pdsc_hr_org_details org,
         rite_pdsc_fun_bu_details bu
WHERE    org.organization_id = prj.carrying_out_organization_id
AND      bu.bu_id = prj.org_id
AND      bu_name = NVL(:P_BU_NAME, bu_name)
AND      org.organization_name = NVL(:P_CARRYING_ORG_NAME, org.organization_name)
AND      prj.project_number = NVL(:P_PROJECT_NUMBER, prj.project_number)
AND      prj.project_name = NVL(:P_PROJECT_NAME, prj.project_name)


--SELECT   org.organization_name,
--         bu_name,
--         prj.*
--FROM     rite_pdsc_pjf_projects_all prj,
--         rite_pdsc_hr_org_details org,
--         rite_pdsc_fun_bu_details bu
----         ,PDSC_USER_ROLES pur
--WHERE    org.organization_id = prj.carrying_out_organization_id
--AND      bu.bu_id = prj.org_id
--AND      bu_name = NVL(:P_BU_NAME, bu_name)
--AND      org.organization_name = NVL(:P_CARRYING_ORG_NAME, org.organization_name)
--AND      prj.project_number = NVL(:P_PROJECT_NUMBER, prj.project_number)
--AND      prj.project_name = NVL(:P_PROJECT_NAME, prj.project_name)
--AND EXISTS  ( SELECT 1
--           FROM   PDSC_USER_ROLES pur
--           WHERE  pur.ATTRIBUTE1 = bu.bu_id
--           AND    pur.USERNAME = :P_USERNAME
--           AND    pur.SECURITY_CONTEXT = 'BUSINESS UNIT'
--           )
--and      pur.ATTRIBUTE1=prj.ORG_ID
--and      prj.ORG_ID = org.ORGANIZATION_ID
--and      org.ORGANIZATION_ID = bu.BU_ID
--and      pur.username=:P_USERNAME
