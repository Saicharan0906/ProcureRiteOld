-- module=PDSC template=PDSCDeliveryTracker method=POST source_type=plsql/block items_per_page=0
-- captured 20260625T101939Z

/*
BEGIN
test_veera_proc('Entered Delivery Tracker ');
pdsc_populate_delivery_tracker(
p_purchasing_document_type =>:purchasing_document_type,
P_purchasing_document_number => :purchasing_document_number,
p_line_number	=>	:line_number	,
p_item	=>	:item	,
p_item_desc	=>	:item_desc	,
p_item_category	=>	:item_category	,
p_uom	=>	:uom	,
p_quantity	=>	:quantity	,
p_supplier	=>	:supplier	,
p_buyer	=>	:buyer	,
p_task_number	=>	:task_number	,
p_task_name	=>	:task_name	,
p_expenditure_type	=>	:expenditure_type	,
p_expenditure_item_date	=>	:expenditure_item_date	,
p_drawings_shared	=>	:drawings_shared	,
p_drawings_approved	=>	:drawings_approved	,
p_drawings_due_date	=>	:drawings_due_date	,
p_inspection_at_site	=>	:inspection_at_site	,
p_inspection_at_vendor	=>	:inspection_at_vendor	,
p_promised_delivery_date	=>	:promised_delivery_date	,
p_need_by_date	=>	:need_by_date	,
p_required_at_site_date	=>	:required_at_site_date	,
p_required_on_site	=>	:required_on_site	,
p_received_date	=>	:received_date	,
p_fabrication_scheduled_date	=>	:fabrication_scheduled_date	,
p_delivered_to_site_date	=>	:delivered_to_site_date,
p_project_number => :project_number,
p_delivery_tracker_id =>:delivery_tracker_id
);
EXCEPTION
WHEN OTHERS THEN
HTP.PRN('{"status":"error","message":"' || SQLERRM || '"}');
test_veera_proc('Error in Delivery Tracker '||SQLERRM);
RAISE_APPLICATION_ERROR(-20001, 'Explicitly invoked error to ensure HTTP 500 status');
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
       'PURCH_DOC_TYPE:' || :purchasing_document_type ||
       ' | PURCH_DOC_NUMBER:' || :purchasing_document_number ||
       ' | LINE_NUMBER:' || :line_number ||
       ' | ITEM:' || :item ||
       ' | ITEM_DESC:' || :item_desc ||
       ' | ITEM_CATEGORY:' || :item_category ||
       ' | UOM:' || :uom ||
       ' | QUANTITY:' || :quantity ||
       ' | SUPPLIER:' || :supplier ||
       ' | BUYER:' || :buyer ||
       ' | TASK_NUMBER:' || :task_number ||
       ' | TASK_NAME:' || :task_name ||
       ' | EXPENDITURE_TYPE:' || :expenditure_type ||
       ' | EXP_ITEM_DATE:' || :expenditure_item_date ||
       ' | DRAWINGS_SHARED:' || :drawings_shared ||
       ' | DRAWINGS_APPROVED:' || :drawings_approved ||
       ' | DRAWINGS_DUE_DATE:' || :drawings_due_date ||
       ' | INSPECTION_AT_SITE:' || :inspection_at_site ||
       ' | INSPECTION_AT_VENDOR:' || :inspection_at_vendor ||
       ' | PROMISED_DELIVERY_DATE:' || :promised_delivery_date ||
       ' | NEED_BY_DATE:' || :need_by_date ||
       ' | REQUIRED_AT_SITE_DATE:' || :required_at_site_date ||
       ' | REQUIRED_ON_SITE:' || :required_on_site ||
       ' | RECEIVED_DATE:' || :received_date ||
       ' | FABRICATION_SCHEDULED_DATE:' || :fabrication_scheduled_date ||
       ' | DELIVERED_TO_SITE_DATE:' || :delivered_to_site_date ||
       ' | PROJECT_NUMBER:' || :project_number ||
       ' | DELIVERY_TRACKER_ID:' || :delivery_tracker_id;

    IF v_num_session_id IS NOT NULL THEN
        RITE_DEBUG_MESSAGES_PKG.RITE_LOG_DEBUG_MESSAGE(
            p_session_id      => v_num_session_id,
            p_user_id         => v_chr_user_name,
            p_page_name       => v_chr_page_name,
            p_api_name        => 'ORDS-PDSCDeliveryTracker',
            p_procedure_name  => 'pdsc_populate_delivery_tracker',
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

    pdsc_populate_delivery_tracker(
p_purchasing_document_type =>:purchasing_document_type,
P_purchasing_document_number => :purchasing_document_number,
p_line_number	=>	:line_number	,
p_item	=>	:item	,
p_item_desc	=>	:item_desc	,
p_item_category	=>	:item_category	,
p_uom	=>	:uom	,
p_quantity	=>	:quantity	,
p_supplier	=>	:supplier	,
p_buyer	=>	:buyer	,
p_task_number	=>	:task_number	,
p_task_name	=>	:task_name	,
p_expenditure_type	=>	:expenditure_type	,
p_expenditure_item_date	=>	:expenditure_item_date	,
p_drawings_shared	=>	:drawings_shared	,
p_drawings_approved	=>	:drawings_approved	,
p_drawings_due_date	=>	:drawings_due_date	,
p_inspection_at_site	=>	:inspection_at_site	,
p_inspection_at_vendor	=>	:inspection_at_vendor	,
p_promised_delivery_date	=>	:promised_delivery_date	,
p_need_by_date	=>	:need_by_date	,
p_required_at_site_date	=>	:required_at_site_date	,
p_required_on_site	=>	:required_on_site	,
p_received_date	=>	:received_date	,
p_fabrication_scheduled_date	=>	:fabrication_scheduled_date	,
p_delivered_to_site_date	=>	:delivered_to_site_date,
p_project_number => :project_number,
p_delivery_tracker_id =>:delivery_tracker_id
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
        p_api_name        => 'ORDS-PDSCDeliveryTracker',
        p_procedure_name  => 'pdsc_populate_delivery_tracker',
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
