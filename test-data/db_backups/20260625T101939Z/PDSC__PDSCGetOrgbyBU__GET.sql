-- module=PDSC template=PDSCGetOrgbyBU method=GET source_type=json/collection items_per_page=25
-- captured 20260625T101939Z

select distinct org.organization_name from RITE_PDSC_PJF_PROJECTS_ALL PRj,rite_pdsc_hr_org_details org, rite_pdsc_fun_bu_details bu
where org.organization_id = prj.carrying_out_organization_id
and bu.bu_id= prj.org_id
and bu.bu_name = :P_BU_NAME
order by org.organization_name
