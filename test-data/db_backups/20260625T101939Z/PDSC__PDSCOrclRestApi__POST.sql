-- module=PDSC template=PDSCOrclRestApi method=POST source_type=plsql/block items_per_page=0
-- captured 20260625T101939Z

DECLARE
    v_num_session_id VARCHAR2(100);
    v_chr_page_name VARCHAR2(100);
    v_chr_user_name VARCHAR2(100);
BEGIN
        v_num_session_id :=owa_util.get_cgi_env('R_TRACE_ID');
        v_chr_page_name :=owa_util.get_cgi_env('R_PAGE_NAME');
        v_chr_user_name :=owa_util.get_cgi_env('R_USER_NAME');

    IF v_num_session_id IS NOT NULL THEN
        RITE_DEBUG_MESSAGES_PKG.RITE_LOG_DEBUG_MESSAGE(
            p_session_id      => v_num_session_id,
            p_user_id         => v_chr_user_name,
            p_page_name       => v_chr_page_name,
            p_api_name        => :p_api_name,
            p_procedure_name  => 'ORDS-PDSCOrclRestApi',
            p_severity_level  => 'INFO',
            p_debug_message   => :p_debug_message,
            p_error_code      => 'ERR-01',
            p_error_details   => NULL,
            p_application     => 'ProcureRite',
            p_record_source   => 'ORDS',
            p_environment     => NULL,
            p_request_id      => NULL,
            p_created_by      => v_chr_user_name
        );
    END IF;

EXCEPTION
    WHEN OTHERS THEN
          OWA_UTIL.STATUS_LINE(409, NULL, FALSE);
          OWA_UTIL.MIME_HEADER('application/json', FALSE);
          OWA_UTIL.HTTP_HEADER_CLOSE;
          HTP.PRN('{"status":"error","message":"' || SQLERRM || '"}');
END;
