-- module=PDSC template=PDSCGetPODetailsForExec method=POST source_type=plsql/block items_per_page=0
-- captured 20260625T101939Z

/*
begin
 test_veera_proc('Entered Req Details' || sysdate);
 test_veera_proc('Entered Req Details :ITEM_NUMBER ' || :item_number);
pdsc_populate_po_details(
P_PO_NUMBER           =>:PO_NUMBER, 
P_PO_ID           =>:PO_ID, 
p_req_id         =>:req_id,      
p_execute_id                   =>:execute_id  , 
p_plan_id                       =>:plan_id,  
p_requisition_number           =>:requisition_number, 
p_item_number                  =>:item_number  ,
p_quantity                     =>:quantity    , 
p_need_by_date                 =>:need_by_date ,
p_ORACLE_PO_HEADER_ID =>:ORACLE_PO_HEADER_ID,
p_ORACLE_PO_LINE_ID =>:ORACLE_PO_LINE_ID,
p_error_details =>:error_details
,p_req_clob  =>:req_clob,
p_status  =>:status,
p_project_number =>:project_number,
p_supplier =>:supplier,
p_supplier_site =>:supplier_site,
p_po_price_entered =>:po_price_entered,
p_rem_qty  =>:remain_qty,
p_total_ord_qty =>:total_ord_qty,
p_planned__qty => :planned_qty
);
exception
 when others then
htp.prn('{"status":"error","message":"' || sqlerrm || '"}');
test_veera_proc('Error in Execute '||sqlerrm);
end;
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
      'po_number=' || :PO_NUMBER || ', '
    || 'po_id=' || :PO_ID || ', '
    || 'req_id=' || :req_id || ', '
    || 'execute_id=' || :execute_id || ', '
    || 'plan_id=' || :plan_id || ', '
    || 'requisition_number=' || :requisition_number || ', '
    || 'item_number=' || :item_number || ', '
    || 'quantity=' || :quantity || ', '
    || 'need_by_date=' || :need_by_date || ', '
    || 'oracle_po_header_id=' || :ORACLE_PO_HEADER_ID || ', '
    || 'oracle_po_line_id=' || :ORACLE_PO_LINE_ID || ', '
    || 'error_details=' || :error_details || ', '
    || 'req_clob=' || :req_clob || ', '
    || 'status=' || :status || ', '
    || 'project_number=' || :project_number || ', '
    || 'supplier=' || :supplier || ', '
    || 'supplier_site=' || :supplier_site || ', '
    || 'po_price_entered=' || :po_price_entered || ', '
    || 'remain_qty=' || :remain_qty || ', '
    || 'total_ord_qty=' || :total_ord_qty || ', '
    || 'planned_qty=' || :planned_qty;

    IF v_num_session_id IS NOT NULL THEN
        RITE_DEBUG_MESSAGES_PKG.RITE_LOG_DEBUG_MESSAGE(
            p_session_id      => v_num_session_id,
            p_user_id         => v_chr_user_name,
            p_page_name       => v_chr_page_name,
            p_api_name        => 'ORDS-PDSCGetPODetailsForExec',
            p_procedure_name  => 'pdsc_populate_po_details',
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

    pdsc_populate_po_details(
        P_PO_NUMBER           =>:PO_NUMBER, 
        P_PO_ID           =>:PO_ID, 
        p_req_id         =>:req_id,      
        p_execute_id                   =>:execute_id  , 
        p_plan_id                       =>:plan_id,  
        p_requisition_number           =>:requisition_number, 
        p_item_number                  =>:item_number  ,
        p_quantity                     =>:quantity    , 
        p_need_by_date                 =>:need_by_date ,
        p_ORACLE_PO_HEADER_ID =>:ORACLE_PO_HEADER_ID,
        p_ORACLE_PO_LINE_ID =>:ORACLE_PO_LINE_ID,
        p_error_details =>:error_details,
        p_req_clob  =>:req_clob,
        p_status  =>:status,
        p_project_number =>:project_number,
        p_supplier =>:supplier,
        p_supplier_site =>:supplier_site,
        p_po_price_entered =>:po_price_entered,
        p_rem_qty  =>:remain_qty,
        p_total_ord_qty =>:total_ord_qty,
        p_planned__qty => :planned_qty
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
        p_api_name        => 'ORDS-PDSCGetPODetailsForExec',
        p_procedure_name  => 'pdsc_populate_po_details',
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
