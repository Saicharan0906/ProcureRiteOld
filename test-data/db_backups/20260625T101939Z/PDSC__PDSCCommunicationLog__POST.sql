-- module=PDSC template=PDSCCommunicationLog method=POST source_type=plsql/block items_per_page=0
-- captured 20260625T101939Z

/*Begin
 test_veera_proc('Entered Communication Log' || sysdate);
 test_veera_proc('BODY_NOTES ' || :BODY_NOTES);
pdsc_populate_communication_log(
P_EXPEDITE_WORKBENCH_ID  =>:EXPEDITE_WORKBENCH_ID  ,
P_COMM_METHOD   =>:COMMUNICATION_METHOD,
P_EXECUTE_ID             =>:EXECUTE_ID            ,
P_EMAIL_TO               =>:EMAIL_TO              ,
P_EMAIL_CC               =>:EMAIL_CC              ,
P_EMAIL_BODY             =>:BODY_NOTES            , 
P_EMAIL_ATTACHMENT       =>:EMAIL_ATTACHMENT   ,
P_CREATED_BY =>:CREATED_BY,
P_SUBJECT =>:SUBJECT 
);
EXCEPTION
 WHEN OTHERS THEN
HTP.PRN('{"status":"error","message":"' || SQLERRM || '"}');
test_veera_proc('Error in Communication Log '||SQLERRM);
END; */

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
           'EXPEDITE_WORKBENCH_ID:' || :EXPEDITE_WORKBENCH_ID ||
           ' | COMMUNICATION_METHOD:' || :COMMUNICATION_METHOD ||
           ' | EXECUTE_ID:' || :EXECUTE_ID ||
           ' | EMAIL_TO:' || :EMAIL_TO ||
           ' | EMAIL_CC:' || :EMAIL_CC ||
           ' | BODY_NOTES:' || :BODY_NOTES ||
           ' | EMAIL_ATTACHMENT:' || :EMAIL_ATTACHMENT ||
           ' | CREATED_BY:' || :CREATED_BY ||
           ' | SUBJECT:' || :SUBJECT;

    IF v_num_session_id IS NOT NULL THEN
        RITE_DEBUG_MESSAGES_PKG.RITE_LOG_DEBUG_MESSAGE(
            p_session_id      => v_num_session_id,
            p_user_id         => v_chr_user_name,
            p_page_name       => v_chr_page_name,
            p_api_name        => 'ORDS-PDSCCommunicationLog',
            p_procedure_name  => 'pdsc_populate_communication_log',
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

    pdsc_populate_communication_log(
P_EXPEDITE_WORKBENCH_ID  =>:EXPEDITE_WORKBENCH_ID  ,
P_COMM_METHOD   =>:COMMUNICATION_METHOD,
P_EXECUTE_ID             =>:EXECUTE_ID            ,
P_EMAIL_TO               =>:EMAIL_TO              ,
P_EMAIL_CC               =>:EMAIL_CC              ,
P_EMAIL_BODY             =>:BODY_NOTES            , 
P_EMAIL_ATTACHMENT       =>:EMAIL_ATTACHMENT   ,
P_CREATED_BY =>:CREATED_BY,
P_SUBJECT =>:SUBJECT 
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
        p_api_name        => 'ORDS-PDSCCommunicationLog',
        p_procedure_name  => 'pdsc_populate_communication_log',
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
