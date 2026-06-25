-- module=PDSC template=PDSCPOAdditonalDetails method=POST source_type=plsql/block items_per_page=0
-- captured 20260625T101939Z

/*Begin
 test_veera_proc('Entered Po Additional Details -' || sysdate);

pdsc_po_additonal_details
(P_PO_NUMBER                =>:PO_NUMBER             ,
P_ACTION_DETAILS           =>:ACTION_DETAILS        ,
P_PLANNED_DATE             =>:PLANNED_DATE          ,
P_ASSIGNEE                 =>:ASSIGNEE              ,
P_STATUS                   =>:STATUS                ,
P_ACTUAL_DATE              =>:ACTUAL_DATE           ,
P_PO_ADD_ID                =>:PO_ADD_ID             ,
P_PO_HEADER_ID             =>:PO_HEADER_ID          ,
P_EXPEDITE_WORKBENCH_ID    =>:EXPEDITE_WORKBENCH_ID,
P_OUTCOME_REMARKS  =>:OUTCOME_REMARKS);
EXCEPTION
 WHEN OTHERS THEN
HTP.PRN('{"status":"error","message":"' || SQLERRM || '"}');
test_veera_proc('Error in Po Additional Details '||SQLERRM);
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
          'po_number=' || :PO_NUMBER || ', '
        || 'action_details=' || :ACTION_DETAILS || ', '
        || 'planned_date=' || :PLANNED_DATE || ', '
        || 'assignee=' || :ASSIGNEE || ', '
        || 'status=' || :STATUS || ', '
        || 'actual_date=' || :ACTUAL_DATE || ', '
        || 'po_add_id=' || :PO_ADD_ID || ', '
        || 'po_header_id=' || :PO_HEADER_ID || ', '
        || 'expedite_workbench_id=' || :EXPEDITE_WORKBENCH_ID || ', '
        || 'outcome_remarks=' || :OUTCOME_REMARKS;

    IF v_num_session_id IS NOT NULL THEN
        RITE_DEBUG_MESSAGES_PKG.RITE_LOG_DEBUG_MESSAGE(
            p_session_id      => v_num_session_id,
            p_user_id         => v_chr_user_name,
            p_page_name       => v_chr_page_name,
            p_api_name        => 'ORDS-PDSCPOAdditonalDetails',
            p_procedure_name  => 'pdsc_po_additonal_details',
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

    pdsc_po_additonal_details(
	P_PO_NUMBER                =>:PO_NUMBER             ,
    P_ACTION_DETAILS           =>:ACTION_DETAILS        ,
    P_PLANNED_DATE             =>:PLANNED_DATE          ,
    P_ASSIGNEE                 =>:ASSIGNEE              ,
    P_STATUS                   =>:STATUS                ,
    P_ACTUAL_DATE              =>:ACTUAL_DATE           ,
    P_PO_ADD_ID                =>:PO_ADD_ID             ,
    P_PO_HEADER_ID             =>:PO_HEADER_ID          ,
    P_EXPEDITE_WORKBENCH_ID    =>:EXPEDITE_WORKBENCH_ID,
    P_OUTCOME_REMARKS  =>:OUTCOME_REMARKS );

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
        p_api_name        => 'ORDS-PDSCPOAdditonalDetails',
        p_procedure_name  => 'pdsc_po_additonal_details',
        p_severity_level  => 'ERROR',
        p_debug_message   => v_debugmsg,
        p_error_code      => SQLCODE,
        p_error_details   => SQLERRM,
        p_application     => 'ProcureRite',
        p_record_source   => 'ORDS',
        p_environment     => NULL,   -- MUST ADD
        p_request_id      => NULL,   -- MUST ADD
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
