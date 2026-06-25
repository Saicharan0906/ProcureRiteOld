-- module=PDSC template=PDSCGetReceiptDetailsForExec method=POST source_type=plsql/block items_per_page=0
-- captured 20260625T101939Z

/*
begin
 test_veera_proc('Entered Req Details' || sysdate);
 test_veera_proc('Entered Req Details :ITEM_NUMBER ' || :item_number);
pdsc_populate_receipt_details(
p_pdsc_receipt_id   =>:pdsc_receipt_id,
p_execute_id        =>:execute_id  , 
p_plan_id           =>:plan_id, 
p_receipt_number    =>:receipt_number,
p_item_number       =>:item_number  ,
p_received_date     =>:received_date,
p_oracle_receipt_id =>:oracle_receipt_id,
p_payload_response  =>:req_clob,
p_status            =>:status,
p_po_id             =>:po_id, 
p_order_quantity    =>:order_quantity,
p_received_quantity =>:received_quantity,
p_returned_quantity =>:returned_quantity,
p_rejected_quantity =>:rejected_quantity,
p_error_message =>:error_message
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
      'pdsc_receipt_id=' || :pdsc_receipt_id || ', '
    || 'execute_id=' || :execute_id || ', '
    || 'plan_id=' || :plan_id || ', '
    || 'receipt_number=' || :receipt_number || ', '
    || 'item_number=' || :item_number || ', '
    || 'received_date=' || TO_CHAR(:received_date,'YYYY-MM-DD HH24:MI:SS') || ', '
    || 'oracle_receipt_id=' || :oracle_receipt_id || ', '
    || 'payload_response=' || :req_clob || ', '
    || 'status=' || :status || ', '
    || 'po_id=' || :po_id || ', '
    || 'order_quantity=' || :order_quantity || ', '
    || 'received_quantity=' || :received_quantity || ', '
    || 'returned_quantity=' || :returned_quantity || ', '
    || 'rejected_quantity=' || :rejected_quantity || ', '
    || 'error_message=' || :error_message;

    IF v_num_session_id IS NOT NULL THEN
        RITE_DEBUG_MESSAGES_PKG.RITE_LOG_DEBUG_MESSAGE(
            p_session_id      => v_num_session_id,
            p_user_id         => v_chr_user_name,
            p_page_name       => v_chr_page_name,
            p_api_name        => 'ORDS-PDSCGetReceiptDetailsForExec',
            p_procedure_name  => 'pdsc_populate_receipt_details',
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

    pdsc_populate_receipt_details(
         p_pdsc_receipt_id   =>:pdsc_receipt_id,
         p_execute_id        =>:execute_id  , 
         p_plan_id           =>:plan_id, 
         p_receipt_number    =>:receipt_number,
         p_item_number       =>:item_number  ,
         p_received_date     =>:received_date,
         p_oracle_receipt_id =>:oracle_receipt_id,
         p_payload_response  =>:req_clob,
         p_status            =>:status,
         p_po_id             =>:po_id, 
         p_order_quantity    =>:order_quantity,
         p_received_quantity =>:received_quantity,
         p_returned_quantity =>:returned_quantity,
         p_rejected_quantity =>:rejected_quantity,
         p_error_message =>:error_message );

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
        p_api_name        => 'ORDS-PDSCGetReceiptDetailsForExec',
        p_procedure_name  => 'pdsc_populate_receipt_details',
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
