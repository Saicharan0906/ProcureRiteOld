-- module=PDSC template=PDSCExecuteDetails method=POST source_type=plsql/block items_per_page=0
-- captured 20260625T101939Z

/*
Begin
 test_veera_proc('Entered Execute' || sysdate);
pdsc_populate_execute_details(
p_plan_line_number  =>:plan_line_number  ,
p_line_number  =>:line_number  ,
p_project_number =>:project_number ,
p_project_name =>:project_name ,
p_line_type =>:line_type,
p_item_number=>:item_number,
p_item_desc=>:item_desc,
p_item_category=>:item_category,
p_task_number=>:task_number,
p_task_name=>:task_name,
p_expenditure_type=>:expenditure_type,
p_planned_start_date=>:planned_start_date,
p_planned_finish_date=>:planned_finish_date,
p_promised_date=>:promised_date,
p_status=>:status,    
p_buyer=>:buyer,    
p_supplier=>:supplier,
p_purchase_requisition=>:purchase_requisition,
p_negotiation=>:negotiation,
p_purchase_order=>:purchase_order,
p_receipt=>:receipt, 
p_planned_quantity=>:planned_quantity,
p_order_quantity=>:order_quantity,
p_total_ordered_quantity=>:total_ordered_quantity,
p_remaining_quantity=>:remaining_quantity,
p_acquisition_strategy_objective=>:acquisition_strategy_objective,
p_subinventory=>:subinventory,
p_status_from_actionlov =>:status_from_actionlov,
p_plan_id => :plan_id,
p_inv_org_name => :inv_org_name,
p_uom =>:uom
);
EXCEPTION
 WHEN OTHERS THEN
HTP.PRN('{"status":"error","message":"' || SQLERRM || '"}');
test_veera_proc('Error in Execute '||SQLERRM);
END;
*/

DECLARE
    v_num_session_id VARCHAR2(100);
    v_chr_page_name  VARCHAR2(100);
    v_chr_user_name  VARCHAR2(100);
    v_debugmsg       CLOB;
BEGIN

    v_num_session_id := OWA_UTIL.get_cgi_env('R_TRACE_ID');
    v_chr_page_name  := OWA_UTIL.get_cgi_env('R_PAGE_NAME');
    v_chr_user_name  := OWA_UTIL.get_cgi_env('R_USER_NAME');

    v_debugmsg :=
       'PLAN_LINE_NUMBER:' || :plan_line_number ||
       ' | LINE_NUMBER:' || :line_number ||
       ' | PROJECT_NUMBER:' || :project_number ||
       ' | PROJECT_NAME:' || :project_name ||
       ' | LINE_TYPE:' || :line_type ||
       ' | ITEM_NUMBER:' || :item_number ||
       ' | ITEM_DESC:' || :item_desc ||
       ' | ITEM_CATEGORY:' || :item_category ||
       ' | TASK_NUMBER:' || :task_number ||
       ' | TASK_NAME:' || :task_name ||
       ' | EXPENDITURE_TYPE:' || :expenditure_type ||
       ' | PLANNED_START_DATE:' || :planned_start_date ||
       ' | PLANNED_FINISH_DATE:' || :planned_finish_date ||
       ' | PROMISED_DATE:' || :promised_date ||
       ' | STATUS:' || :status ||
       ' | BUYER:' || :buyer ||
       ' | SUPPLIER:' || :supplier ||
       ' | PURCHASE_REQUISITION:' || :purchase_requisition ||
       ' | NEGOTIATION:' || :negotiation ||
       ' | PURCHASE_ORDER:' || :purchase_order ||
       ' | RECEIPT:' || :receipt ||
       ' | PLANNED_QUANTITY:' || :planned_quantity ||
       ' | ORDER_QUANTITY:' || :order_quantity ||
       ' | TOTAL_ORDERED_QUANTITY:' || :total_ordered_quantity ||
       ' | REMAINING_QUANTITY:' || :remaining_quantity ||
       ' | ACQ_STRATEGY_OBJECTIVE:' || :acquisition_strategy_objective ||
       ' | SUBINVENTORY:' || :subinventory ||
       ' | STATUS_FROM_ACTIONLOV:' || :status_from_actionlov ||
       ' | PLAN_ID:' || :plan_id ||
       ' | INV_ORG_NAME:' || :inv_org_name ||
       ' | UOM:' || :uom;

    IF v_num_session_id IS NOT NULL THEN
        RITE_DEBUG_MESSAGES_PKG.RITE_LOG_DEBUG_MESSAGE(
            p_session_id      => v_num_session_id,
            p_user_id         => v_chr_user_name,
            p_page_name       => v_chr_page_name,
            p_api_name        => 'ORDS-PDSCExecuteDetails',
            p_procedure_name  => 'pdsc_populate_execute_details',
            p_severity_level  => 'INFO',
            p_debug_message   => v_debugmsg,
            p_error_code      => NULL,
            p_error_details   => NULL,
            p_application     => 'ProcureRite',
            p_record_source   => 'ORDS',
            p_environment     => NULL,
            p_request_id      => NULL,
            p_created_by      => v_chr_user_name
        );
    END IF;

    pdsc_populate_execute_details(
p_plan_line_number  =>:plan_line_number  ,
p_line_number  =>:line_number  ,
p_project_number =>:project_number ,
p_project_name =>:project_name ,
p_line_type =>:line_type,
p_item_number=>:item_number,
p_item_desc=>:item_desc,
p_item_category=>:item_category,
p_task_number=>:task_number,
p_task_name=>:task_name,
p_expenditure_type=>:expenditure_type,
p_planned_start_date=>:planned_start_date,
p_planned_finish_date=>:planned_finish_date,
p_promised_date=>:promised_date,
p_status=>:status,    
p_buyer=>:buyer,    
p_supplier=>:supplier,
p_purchase_requisition=>:purchase_requisition,
p_negotiation=>:negotiation,
p_purchase_order=>:purchase_order,
p_receipt=>:receipt, 
p_planned_quantity=>:planned_quantity,
p_order_quantity=>:order_quantity,
p_total_ordered_quantity=>:total_ordered_quantity,
p_remaining_quantity=>:remaining_quantity,
p_acquisition_strategy_objective=>:acquisition_strategy_objective,
p_subinventory=>:subinventory,
p_status_from_actionlov =>:status_from_actionlov,
p_plan_id => :plan_id,
p_inv_org_name => :inv_org_name,
p_uom =>:uom
);

    OWA_UTIL.STATUS_LINE(200, NULL, FALSE);
    OWA_UTIL.MIME_HEADER('application/json', FALSE);
    OWA_UTIL.HTTP_HEADER_CLOSE;

    HTP.PRN('{"status":"success"}');

EXCEPTION
    WHEN OTHERS THEN
        IF v_num_session_id IS NOT NULL THEN
    RITE_DEBUG_MESSAGES_PKG.RITE_LOG_DEBUG_MESSAGE(
        p_session_id      => v_num_session_id,
        p_user_id         => v_chr_user_name,
        p_page_name       => v_chr_page_name,
        p_api_name        => 'ORDS-PDSCExecuteDetails',
        p_procedure_name  => 'pdsc_populate_execute_details',
        p_severity_level  => 'ERROR',
        p_debug_message   => v_debugmsg,
        p_error_code      => SQLCODE,
        p_error_details   => SQLERRM,
        p_application     => 'ProcureRite',
        p_record_source   => 'ORDS',
        p_environment     => NULL,   
        p_request_id      => NULL,   
        p_created_by      => v_chr_user_name
    );
END IF;
        OWA_UTIL.STATUS_LINE(500, NULL, FALSE);
        OWA_UTIL.MIME_HEADER('application/json', FALSE);
        OWA_UTIL.HTTP_HEADER_CLOSE;

        HTP.PRN(
          '{"status":"error","code":"' || SQLCODE ||
          '","message":"' || SQLERRM || '"}'
        );
END;
