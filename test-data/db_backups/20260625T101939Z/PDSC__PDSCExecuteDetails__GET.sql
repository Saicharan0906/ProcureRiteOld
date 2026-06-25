-- module=PDSC template=PDSCExecuteDetails method=GET source_type=json/collection items_per_page=150
-- captured 20260625T101939Z

SELECT
  execute_id,  plan_line_number,
    line_number,
    project_number,
    project_name,
    line_type,
    item_number,
    item_desc,
    item_category,
    task_number,
    task_name,
    expenditure_type,
    planned_start_date,
    planned_finish_date,
    promised_date,
    status,
    buyer,
    supplier,
     (SELECT LISTAGG(atp_req.REQUISITION_NUMBER, ', ') WITHIN GROUP (ORDER BY atp_req.REQUISITION_NUMBER)
     FROM rite_pdsc_req_details atp_req
     WHERE atp_req.execute_id = execute.execute_id
     GROUP BY atp_req.execute_id) AS  purchase_requisition,
    negotiation,
     (SELECT LISTAGG(atp_po.po_number, ', ') WITHIN GROUP (ORDER BY atp_po.po_number)
     FROM rite_pdsc_po_details atp_po
     WHERE atp_po.execute_id = execute.execute_id
     GROUP BY atp_po.execute_id) AS  purchase_order,
    receipt,
    planned_quantity,
    order_quantity,
    NVL(total_ordered_quantity, (SELECT SUM(p.quantity) FROM rite_pdsc_po_details p WHERE p.execute_id = execute.execute_id)) total_ordered_quantity,
    NVL(remaining_quantity, planned_quantity - NVL((SELECT SUM(p.quantity) FROM rite_pdsc_po_details p WHERE p.execute_id = execute.execute_id), 0)) remaining_quantity,
    acquisition_strategy_objective,
    subinventory,
    PLAN_ID,INV_ORG_NAME,UOM,planned_cost, currency_code,Requested_Delivery_Date ,
destination_type, organization_code, critical_flag,supplier_email_address,task_id ,
EXPENDITURE_TYPE_ID , 
inventory_org_id ,negotiation_hdr_id,tag_number,
rite_get_total_onhand_qty(execute.item_number,execute.INV_ORG_NAME) item_onHand,
 LEAD_TIME, NVL(SUPPLY_PLAN_INITIATED,'No') SUPPLY_PLAN_INITIATED
FROM
    rite_pdsc_execute_details execute
WHERE
        project_number = NVL(:P_PROJECT_NUMBER,project_number)
    AND nvl(lower(status),'XX') <> 'closed'
      and critical_flag = nvl(:P_CRITICAL_FLAG,critical_flag)
UNION ALL
SELECT
 NULL execute_id,   line_number "PLAN_LINE_NUMBER",
    NULL        "LINE_NUMBER",
    project_number,
    NULL        project_name,
    line_type,
    item_number,
    item_desc,
    item_category,
    task_number,
    task_name,
    expenditure_type,
    planned_start_date,
    planned_finish_date,
    NULL        promised_date,
    status,
    buyer        buyer,
    supplier        supplier,
    NULL        purchase_requisition,
    NULL        negotiation,
    NULL        purchase_order,
    NULL        receipt,
    planned_quantity,
    0           order_quantity,
    0           total_ordered_quantity,
    0           remaining_quantity,
    acquisition_strategy_objective,
    NULL        subinventory,
    PLAN_ID,INV_ORG_NAME,UOM,planned_cost, currency_code,Requested_Delivery_Date ,
destination_type, organization_code,critical_flag,supplier_email_address,task_id ,
EXPENDITURE_TYPE_ID , 
inventory_org_id , null negotiation_hdr_id,tag_number,
rite_get_total_onhand_qty(plan.item_number,plan.INV_ORG_NAME) item_onHand,
 LEAD_TIME,'No' SUPPLY_PLAN_INITIATED
FROM
    rite_pdsc_plan_details plan
WHERE
        project_number = NVL(:P_PROJECT_NUMBER,project_number)
    AND lower(status) <> 'draft' AND NOT EXISTS (Select 1 from rite_pdsc_execute_details execute
    where plan.plan_id = execute.plan_id)
    and critical_flag = nvl(:P_CRITICAL_FLAG,critical_flag)
    order by 2
