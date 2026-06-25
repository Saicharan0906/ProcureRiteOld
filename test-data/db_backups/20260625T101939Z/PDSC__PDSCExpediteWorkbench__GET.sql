-- module=PDSC template=PDSCExpediteWorkbench method=GET source_type=json/collection items_per_page=100
-- captured 20260625T101939Z

SELECT   DISTINCT EXP.purchasing_document_type,
         EXP.line_number,
         plan.item_number item,
         plan.item_desc,
         plan.item_category,
         plan.uom,
         EXP.quantity,
         rpopd.supplier,
         --exp.SUPPLIER                     ,
         plan.buyer,
         plan.task_number,
         plan.task_name,
         plan.expenditure_type,
         EXP.expenditure_item_date,
         EXP.drawings_shared,
         EXP.drawings_approved,
         EXP.drawings_due_date,
         EXP.inspection_at_site,
         EXP.inspection_at_vendor,
         EXP.promised_delivery_date,
         EXP.need_by_date,
         EXP.required_at_site_date,
         EXP.required_on_site,
         EXP.received_date,
         EXP.fabrication_scheduled_date,
         EXP.delivered_to_site_date,
         plan.project_number,
         EXP.expedite_workbench_id,
         EXP.purchasing_document_number,
         rpopd.line_num po_line_number,
         rpopd.shipment_num po_line_location_num,
         NULL attachment,
         EXP.execute_id,
         plan.supplier_email_address,
         (
           SELECT   email_address
           FROM     rite_pdsc_buyer_details
           WHERE    buyer_name = plan.buyer
           AND      rownum = 1
         ) buyer_email,
         rpopd.po_header_id,
         pdsc_get_recent_communications (EXP.expedite_workbench_id, 'Notes') communication_notes,
         pdsc_get_recent_communications (EXP.expedite_workbench_id, 'Email') email_communication,
         (
           SELECT   listagg(
                      communication_method || ':-' || created_by || ': ' || to_char(creation_date, 'DD-MM-RRRR HH:MI:SS') || chr(10) || body,
                      chr(10) || chr(10)
                    ) WITHIN GROUP (
                      ORDER BY comm_log_id desc
                    )
           FROM     rite_pdsc_communication_log comm
           WHERE    comm.expedite_workbench_id = EXP.expedite_workbench_id
           AND      body IS NOT NULL
           AND      communication_method = 'Notes'
           GROUP BY comm.expedite_workbench_id
         ) notes_history,
         rpopd.line_status,
         plan.currency_code,
         EXP.execution_project_name,
         EXP.execution_project_id
FROM     rite_pdsc_expedite_workbench EXP,
         rite_pdsc_execute_details EXECUTE,
         rite_pdsc_plan_details plan,
         rite_pdsc_po_details rppd,
         rite_pdsc_oracle_po_details rpopd,
         rite_pdsc_po_additional_actions po_additional
WHERE   1=1
AND      EXP.execute_id = EXECUTE.execute_id
AND      EXECUTE.plan_id = plan.plan_id
AND      plan.project_number = NVL(:p_project_number,plan.project_number)
AND      EXP.purchasing_document_number = NVL(:p_po_number, EXP.purchasing_document_number)
AND      plan.critical_flag = NVL(:p_critical_flag, plan.critical_flag)
--AND      plan.supplier = NVL(:p_supplier, plan.supplier)
AND      1 = NVL(:p_supplier,1)
AND      rppd.execute_id = EXECUTE.execute_id
AND      rppd.po_number = rpopd.po_number(+)
AND      EXP.purchasing_document_number = rppd.po_number
AND      EXP.purchasing_document_number IS NOT NULL
AND      EXP.expedite_workbench_id = po_additional.expedite_workbench_id(+)
AND      NVL(po_additional.assignee, 'XX') = NVL(:p_assignee, NVL(po_additional.assignee, 'XX'))
    AND plan.enable_expediting = nvl(:p_enable_expediting, plan.enable_expediting)
    AND nvl(rpopd.item_number, 1) = nvl(:p_item_num,
                                            nvl(rpopd.item_number, 1))
    AND rpopd.supplier = nvl(:p_supplier, rpopd.supplier)
    AND rpopd.purchasing_category = nvl(:p_item_category, rpopd.purchasing_category)
    AND rpopd.project_task_name = nvl(:p_task_name, rpopd.project_task_name)
    AND rpopd.project_owning_org = nvl(:p_project_org, rpopd.project_owning_org)
     AND plan.business_unit = nvl(:p_bu, plan.business_unit)
ORDER BY EXP.purchasing_document_number
