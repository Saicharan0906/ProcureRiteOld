-- module=PDSC template=PDSCExpediteWorkbench method=POST source_type=plsql/block items_per_page=0
-- captured 20260625T101939Z

/*BEGIN
test_veera_proc('Entered Expedite Workbench ');
pdsc_populate_expedite_workbench(
p_purchasing_document_number => :po_number,
p_line_number	=>	:line_number	,
p_item	=>	:item	,
p_quantity	=>	:quantity	,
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
p_expedite_workbench_id  => :expedite_workbench_id,
p_execute_id =>:execute_id,
p_attachments =>:attachment,
p_file_name =>:file_name,
p_execution_project_name =>:execution_project_name,
p_execution_project_id =>:execution_project_id
);

EXCEPTION
WHEN OTHERS THEN
HTP.PRN('{"status":"error","message":"' || SQLERRM || '"}');
test_veera_proc('Error in Expedite Workbench '||SQLERRM);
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
      'purchasing_document_number=' || :po_number || ', '
    || 'line_number=' || :line_number || ', '
    || 'item=' || :item || ', '
    || 'quantity=' || :quantity || ', '
    || 'drawings_shared=' || :drawings_shared || ', '
    || 'drawings_approved=' || :drawings_approved || ', '
    || 'drawings_due_date=' || TO_CHAR(:drawings_due_date, 'YYYY-MM-DD HH24:MI:SS') || ', '
    || 'inspection_at_site=' || :inspection_at_site || ', '
    || 'inspection_at_vendor=' || :inspection_at_vendor || ', '
    || 'promised_delivery_date=' || TO_CHAR(:promised_delivery_date, 'YYYY-MM-DD HH24:MI:SS') || ', '
    || 'need_by_date=' || TO_CHAR(:need_by_date, 'YYYY-MM-DD HH24:MI:SS') || ', '
    || 'required_at_site_date=' || TO_CHAR(:required_at_site_date, 'YYYY-MM-DD HH24:MI:SS') || ', '
    || 'required_on_site=' || :required_on_site || ', '
    || 'received_date=' || TO_CHAR(:received_date, 'YYYY-MM-DD HH24:MI:SS') || ', '
    || 'fabrication_scheduled_date=' || TO_CHAR(:fabrication_scheduled_date, 'YYYY-MM-DD HH24:MI:SS') || ', '
    || 'delivered_to_site_date=' || TO_CHAR(:delivered_to_site_date, 'YYYY-MM-DD HH24:MI:SS') || ', '
    || 'project_number=' || :project_number || ', '
    || 'expedite_workbench_id=' || :expedite_workbench_id || ', '
    || 'execute_id=' || :execute_id || ', '
    || 'attachments=' || :attachment || ', '
    || 'file_name=' || :file_name || ', '
    || 'execution_project_name=' || :execution_project_name || ', '
    || 'execution_project_id=' || :execution_project_id;

    IF v_num_session_id IS NOT NULL THEN
        RITE_DEBUG_MESSAGES_PKG.RITE_LOG_DEBUG_MESSAGE(
            p_session_id      => v_num_session_id,
            p_user_id         => v_chr_user_name,
            p_page_name       => v_chr_page_name,
            p_api_name        => 'ORDS-PDSCExpediteWorkbench',
            p_procedure_name  => 'pdsc_populate_expedite_workbench',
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

    pdsc_populate_expedite_workbench(
         p_purchasing_document_number => :po_number,
         p_line_number	=>	:line_number	,
         p_item	=>	:item	,
         p_quantity	=>	:quantity	,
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
         p_expedite_workbench_id  => :expedite_workbench_id,
         p_execute_id =>:execute_id,
         p_attachments =>:attachment,
         p_file_name =>:file_name,
         p_execution_project_name =>:execution_project_name,
         p_execution_project_id =>:execution_project_id );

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
        p_api_name        => 'ORDS-PDSCExpediteWorkbench',
        p_procedure_name  => 'pdsc_populate_expedite_workbench',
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
