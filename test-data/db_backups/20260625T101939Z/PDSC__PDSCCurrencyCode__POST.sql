-- module=PDSC template=PDSCCurrencyCode method=POST source_type=plsql/block items_per_page=0
-- captured 20260625T101939Z

DECLARE
    v_num_session_id VARCHAR2(100);
    v_chr_page_name VARCHAR2(100);
    v_chr_user_name VARCHAR2(100);
    v_num_cnt NUMBER;
BEGIN
        v_num_session_id :=owa_util.get_cgi_env('R_TRACE_ID');
        v_chr_page_name :=owa_util.get_cgi_env('R_PAGE_NAME');
        v_chr_user_name :=owa_util.get_cgi_env('R_USER_NAME');

            IF v_num_session_id IS NOT NULL THEN
                RITE_DEBUG_MESSAGES_PKG.RITE_LOG_DEBUG_MESSAGE(
                p_session_id     => v_num_session_id,
                p_user_id       => v_chr_user_name ,
                p_page_name     => v_chr_page_name,
                p_api_name      => 'ORDS-PDSCCurrencyCode',
                p_procedure_name => NULL,
                p_severity_level => 'INFO' ,
                p_debug_message =>'p_currency_code:' || :p_currency_code ||
                                  ' p_name:' || :p_name,
                p_error_code     => 'ERR-01' ,
                p_error_details  => NULL,
                p_application    => 'PDSC',
                p_record_source  => NULL,
                p_environment    => NULL ,
                p_request_id     => NULL ,
                p_created_by     => v_chr_user_name );
            END IF;

SELECT COUNT(*) INTO v_num_cnt FROM RITE_PDSC_CURRENCY_CODE
WHERE CURRENCY_CODE =:p_currency_code;

    IF v_num_cnt=0 THEN

	INSERT INTO RITE_PDSC_CURRENCY_CODE (
        CURRENCY_CODE,
        NAME
	)
	VALUES (
        :p_currency_code,
        :p_name
	);
ELSE

UPDATE RITE_PDSC_CURRENCY_CODE
SET
    NAME=:p_name
WHERE
     CURRENCY_CODE = :p_currency_code;

END IF;
COMMIT;

EXCEPTION
    WHEN OTHERS THEN
    IF v_num_session_id IS NOT NULL THEN
                RITE_DEBUG_MESSAGES_PKG.RITE_LOG_DEBUG_MESSAGE(
                p_session_id     => v_num_session_id,
                p_user_id       => v_chr_user_name ,
                p_page_name     => v_chr_page_name,
                p_api_name      => 'ORDS-PDSCCurrencyCode',
                p_procedure_name => NULL,
                p_severity_level => 'ERROR' ,
                p_debug_message =>  SQLERRM,
                p_error_code     => 'ERR-01' ,
                p_error_details  => SQLERRM,
                p_application    => 'PDSC' ,
                p_record_source  => NULL,
                p_environment    => NULL ,
                p_request_id     => NULL ,
                p_created_by     => v_chr_user_name );
            END IF;
END;
