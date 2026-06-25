-- module=PDSC template=PDSCPlanDetails method=GET source_type=json/collection items_per_page=150
-- captured 20260625T101939Z

/*SELECT plan.*, rite_get_total_onhand_qty(plan.item_number,plan.INV_ORG_NAME) item_onHand FROM rite_pdsc_plan_details plan, RITE_PDSC_PJF_PROJECTS_ALL prj
    where plan.project_id= prj.project_id
    and prj.project_number = NVL(:P_PROJECT_NUMBER,prj.project_number)
    AND NVL(plan.item_category,1) = NVL( NVL(:P_ITEM_CATEGORY, plan.item_category),1)
    and NVL(PLAN.STATUS,1) = NVL(nvl(:P_STATUS, PLAN.STATUS),1)
    and NVL(buyer,1) = NVL(NVL(:P_BUYER,BUYER),1)
    Order by LINE_NUMBER */

--SELECT   plan.*,
--         rite_get_total_onhand_qty(plan.item_number, plan.inv_org_name) item_onhand
--FROM     rite_pdsc_plan_details plan,
--         rite_pdsc_pjf_projects_all prj,
--         PDSC_USER_ROLES pur
--WHERE    plan.project_id = prj.project_id
--AND      prj.project_number = NVL(:P_PROJECT_NUMBER, prj.project_number)
--AND      NVL(plan.item_category, 1) = NVL(NVL(:P_ITEM_CATEGORY, plan.item_category), 1)
--AND      NVL(plan.status, 1) = NVL(NVL(:P_STATUS, plan.status), 1)
--AND      NVL(buyer, 1) = NVL(NVL(:P_BUYER, buyer), 1)
--AND      plan.BUSINESS_UNIT_ID = pur.ATTRIBUTE1
--AND      pur.ATTRIBUTE1 = prj.ORG_ID
--AND      pur.username = :P_USERNAME
--ORDER BY line_number

SELECT 
	plan.*,
	rite_get_total_onhand_qty(plan.item_number,plan.INV_ORG_NAME) item_onHand 
FROM rite_pdsc_plan_details plan, 
	RITE_PDSC_PJF_PROJECTS_ALL prj
where plan.project_id= prj.project_id
    and prj.project_number = NVL(:P_PROJECT_NUMBER,prj.project_number)
    AND NVL(plan.item_category,1) = NVL( NVL(:P_ITEM_CATEGORY, plan.item_category),1)
    and NVL(PLAN.STATUS,1) = NVL(nvl(:P_STATUS, PLAN.STATUS),1)
    and NVL(buyer,1) = NVL(NVL(:P_BUYER,BUYER),1)
	and pdsc_user_access(
	:P_USERNAME,
    'BUSINESS UNIT',
    TO_CHAR(plan.BUSINESS_UNIT),
	NULL
	) = 'YES'
    Order by LINE_NUMBER
