-- module=PDSC template=PDSCAppMaintenance method=POST source_type=plsql/block items_per_page=0
-- captured 20260625T101939Z

/*Begin
 test_veera_proc('Entered Application Maintenance' || sysdate);

 pdsc_populate_app_maintenance (P_BUSINESS_UNIT                  =>:BUSINESS_UNIT                  ,
P_BUSINESS_UNIT_ID               =>:BUSINESS_UNIT_ID               ,
P_CONTENT_SERVER                 =>:CONTENT_SERVER                 ,
P_SEVER_URL                      =>:SEVER_URL                      ,
P_INSTANCE_URL                   =>:INSTANCE_URL                   ,
P_EXTERNALLY_MANAGED             =>:EXTERNALLY_MANAGED             ,
P_NEGOTIATED_BY_PREPARER         =>:NEGOTIATED_BY_PREPARER         ,
P_BUYER_MANAGED_TRANSPORT        =>:BUYER_MANAGED_TRANSPORT        ,
P_RECEIPT_REQUIRED               =>:RECEIPT_REQUIRED               ,
P_INSPECTION_REQUIRED            =>:INSPECTION_REQUIRED            ,
P_PAY_ON_RECEIPT                 =>:PAY_ON_RECEIPT                 ,
P_RECEIPT_ROUTING                =>:RECEIPT_ROUTING                ,
P_RECEIPT_ROUTING_ID             =>:RECEIPT_ROUTING_ID             ,
P_INVOICE_CLOSE_TOLERANCE_PERCENT=>:INVOICE_CLOSE_TOL_PERCENT,
P_INVOICE_MATCH_OPTION_CODE      =>:INVOICE_MATCH_OPTION_CODE      ,
P_RECEIPT_CLOSE_TOLERANCE_PERCENT=>:RECEIPT_CLOSE_TOL_PERCENT,
P_REQUIRED_ACKNOWLEDGMENT        =>:REQUIRED_ACKNOWLEDGMENT        ,
P_SUPPLIER_COMMUNICATION_METHOD  =>:SUPPLIER_COMMUNICATION_METHOD  ,
P_RECEIPT_SOURCE_CODE            =>:RECEIPT_SOURCE_CODE            ,
P_SOURCE_DOCUMENT_CODE           =>:SOURCE_DOCUMENT_CODE           ,
P_TRANSACTION_TYPE               =>:TRANSACTION_TYPE               ,
P_AUTO_TRANSACT_CODE             =>:AUTO_TRANSACT_CODE             ,
P_NEGOTIATION_TYPE               =>:NEGOTIATION_TYPE               ,
P_NEGOTIATION_STYLEID            =>:NEGOTIATION_STYLEID            ,
P_NEGOTIATION_STYLE              =>:NEGOTIATION_STYLE              ,
P_PRICE_PRECISION                =>:PRICE_PRECISION                ,
P_NEGOTIATION_LAYOUT_NAME        =>:NEGOTIATION_LAYOUT_NAME        ,
P_RESPONSE_LAYOUT_NAME           =>:RESPONSE_LAYOUT_NAME           ,
P_RESPONSE_VISIBILITY            =>:RESPONSE_VISIBILITY            ,
P_RANKING_METHOD                 =>:RANKING_METHOD                 ,
P_RFQ_OUTCOME                    =>:RFQ_OUTCOME                    ,
P_CONTRACT_TERMS_LAYOUT          =>:CONTRACT_TERMS_LAYOUT          ,
P_GROUP_TYPE                     =>:GROUP_TYPE                     ,
P_LINE_TYPE                      =>:LINE_TYPE                      ,
P_PRICE_BREAK_TYPE               =>:PRICE_BREAK_TYPE               ,
P_DISPLAY_TARGET_PRICE           =>:DISPLAY_TARGET_PRICE_FLAG      ,
P_LINE_TYPE_ID                   =>:LINE_TYPE_ID                   ,
P_CREATED_BY =>:CREATED_BY,
P_APP_MAIN_SEQ_ID =>:APP_MAIN_SEQ_ID,
P_SHOW_ONHAND =>:SHOW_ON_HAND,
P_PROJECT_TEMPLATE =>:PROJECT_TEMPLATE,
P_INVOICE_MATCH_OPTION =>:INVOICE_MATCH_OPTION
);
EXCEPTION
 WHEN OTHERS THEN
HTP.PRN('{"status":"error","message":"' || SQLERRM || '"}');
test_veera_proc('Error in Application Maintenance '||SQLERRM);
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
       'BUSINESS_UNIT:' || :BUSINESS_UNIT ||
       ' | BUSINESS_UNIT_ID:' || :BUSINESS_UNIT_ID ||
       ' | CONTENT_SERVER:' || :CONTENT_SERVER ||
       ' | SEVER_URL:' || :SEVER_URL ||
       ' | INSTANCE_URL:' || :INSTANCE_URL ||
       ' | EXTERNALLY_MANAGED:' || :EXTERNALLY_MANAGED ||
       ' | NEGOTIATED_BY_PREPARER:' || :NEGOTIATED_BY_PREPARER ||
       ' | BUYER_MANAGED_TRANSPORT:' || :BUYER_MANAGED_TRANSPORT ||
       ' | RECEIPT_REQUIRED:' || :RECEIPT_REQUIRED ||
       ' | INSPECTION_REQUIRED:' || :INSPECTION_REQUIRED ||
       ' | PAY_ON_RECEIPT:' || :PAY_ON_RECEIPT ||
       ' | RECEIPT_ROUTING:' || :RECEIPT_ROUTING ||
       ' | RECEIPT_ROUTING_ID:' || :RECEIPT_ROUTING_ID ||
       ' | INVOICE_CLOSE_TOL_PERCENT:' || :INVOICE_CLOSE_TOL_PERCENT ||
       ' | INVOICE_MATCH_OPTION_CODE:' || :INVOICE_MATCH_OPTION_CODE ||
       ' | RECEIPT_CLOSE_TOL_PERCENT:' || :RECEIPT_CLOSE_TOL_PERCENT ||
       ' | REQUIRED_ACKNOWLEDGMENT:' || :REQUIRED_ACKNOWLEDGMENT ||
       ' | SUPPLIER_COMM_METHOD:' || :SUPPLIER_COMMUNICATION_METHOD ||
       ' | RECEIPT_SOURCE_CODE:' || :RECEIPT_SOURCE_CODE ||
       ' | SOURCE_DOCUMENT_CODE:' || :SOURCE_DOCUMENT_CODE ||
       ' | TRANSACTION_TYPE:' || :TRANSACTION_TYPE ||
       ' | AUTO_TRANSACT_CODE:' || :AUTO_TRANSACT_CODE ||
       ' | NEGOTIATION_TYPE:' || :NEGOTIATION_TYPE ||
       ' | NEGOTIATION_STYLEID:' || :NEGOTIATION_STYLEID ||
       ' | NEGOTIATION_STYLE:' || :NEGOTIATION_STYLE ||
       ' | PRICE_PRECISION:' || :PRICE_PRECISION ||
       ' | NEGOTIATION_LAYOUT_NAME:' || :NEGOTIATION_LAYOUT_NAME ||
       ' | RESPONSE_LAYOUT_NAME:' || :RESPONSE_LAYOUT_NAME ||
       ' | RESPONSE_VISIBILITY:' || :RESPONSE_VISIBILITY ||
       ' | RANKING_METHOD:' || :RANKING_METHOD ||
       ' | RFQ_OUTCOME:' || :RFQ_OUTCOME ||
       ' | CONTRACT_TERMS_LAYOUT:' || :CONTRACT_TERMS_LAYOUT ||
       ' | GROUP_TYPE:' || :GROUP_TYPE ||
       ' | LINE_TYPE:' || :LINE_TYPE ||
       ' | PRICE_BREAK_TYPE:' || :PRICE_BREAK_TYPE ||
       ' | DISPLAY_TARGET_PRICE_FLAG:' || :DISPLAY_TARGET_PRICE_FLAG ||
       ' | LINE_TYPE_ID:' || :LINE_TYPE_ID ||
       ' | CREATED_BY:' || :CREATED_BY ||
       ' | APP_MAIN_SEQ_ID:' || :APP_MAIN_SEQ_ID ||
       ' | SHOW_ON_HAND:' || :SHOW_ON_HAND ||
       ' | PROJECT_TEMPLATE:' || :PROJECT_TEMPLATE ||
       ' | INVOICE_MATCH_OPTION:' || :INVOICE_MATCH_OPTION;

    IF v_num_session_id IS NOT NULL THEN
        RITE_DEBUG_MESSAGES_PKG.RITE_LOG_DEBUG_MESSAGE(
            p_session_id      => v_num_session_id,
            p_user_id         => v_chr_user_name,
            p_page_name       => v_chr_page_name,
            p_api_name        => 'ORDS-PDSCAppMaintenance',
            p_procedure_name  => 'pdsc_populate_app_maintenance',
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

    pdsc_populate_app_maintenance (P_BUSINESS_UNIT                  =>:BUSINESS_UNIT                  ,
P_BUSINESS_UNIT_ID               =>:BUSINESS_UNIT_ID               ,
P_CONTENT_SERVER                 =>:CONTENT_SERVER                 ,
P_SEVER_URL                      =>:SEVER_URL                      ,
P_INSTANCE_URL                   =>:INSTANCE_URL                   ,
P_EXTERNALLY_MANAGED             =>:EXTERNALLY_MANAGED             ,
P_NEGOTIATED_BY_PREPARER         =>:NEGOTIATED_BY_PREPARER         ,
P_BUYER_MANAGED_TRANSPORT        =>:BUYER_MANAGED_TRANSPORT        ,
P_RECEIPT_REQUIRED               =>:RECEIPT_REQUIRED               ,
P_INSPECTION_REQUIRED            =>:INSPECTION_REQUIRED            ,
P_PAY_ON_RECEIPT                 =>:PAY_ON_RECEIPT                 ,
P_RECEIPT_ROUTING                =>:RECEIPT_ROUTING                ,
P_RECEIPT_ROUTING_ID             =>:RECEIPT_ROUTING_ID             ,
P_INVOICE_CLOSE_TOLERANCE_PERCENT=>:INVOICE_CLOSE_TOL_PERCENT,
P_INVOICE_MATCH_OPTION_CODE      =>:INVOICE_MATCH_OPTION_CODE      ,
P_RECEIPT_CLOSE_TOLERANCE_PERCENT=>:RECEIPT_CLOSE_TOL_PERCENT,
P_REQUIRED_ACKNOWLEDGMENT        =>:REQUIRED_ACKNOWLEDGMENT        ,
P_SUPPLIER_COMMUNICATION_METHOD  =>:SUPPLIER_COMMUNICATION_METHOD  ,
P_RECEIPT_SOURCE_CODE            =>:RECEIPT_SOURCE_CODE            ,
P_SOURCE_DOCUMENT_CODE           =>:SOURCE_DOCUMENT_CODE           ,
P_TRANSACTION_TYPE               =>:TRANSACTION_TYPE               ,
P_AUTO_TRANSACT_CODE             =>:AUTO_TRANSACT_CODE             ,
P_NEGOTIATION_TYPE               =>:NEGOTIATION_TYPE               ,
P_NEGOTIATION_STYLEID            =>:NEGOTIATION_STYLEID            ,
P_NEGOTIATION_STYLE              =>:NEGOTIATION_STYLE              ,
P_PRICE_PRECISION                =>:PRICE_PRECISION                ,
P_NEGOTIATION_LAYOUT_NAME        =>:NEGOTIATION_LAYOUT_NAME        ,
P_RESPONSE_LAYOUT_NAME           =>:RESPONSE_LAYOUT_NAME           ,
P_RESPONSE_VISIBILITY            =>:RESPONSE_VISIBILITY            ,
P_RANKING_METHOD                 =>:RANKING_METHOD                 ,
P_RFQ_OUTCOME                    =>:RFQ_OUTCOME                    ,
P_CONTRACT_TERMS_LAYOUT          =>:CONTRACT_TERMS_LAYOUT          ,
P_GROUP_TYPE                     =>:GROUP_TYPE                     ,
P_LINE_TYPE                      =>:LINE_TYPE                      ,
P_PRICE_BREAK_TYPE               =>:PRICE_BREAK_TYPE               ,
P_DISPLAY_TARGET_PRICE           =>:DISPLAY_TARGET_PRICE_FLAG      ,
P_LINE_TYPE_ID                   =>:LINE_TYPE_ID                   ,
P_CREATED_BY =>:CREATED_BY,
P_APP_MAIN_SEQ_ID =>:APP_MAIN_SEQ_ID,
P_SHOW_ONHAND =>:SHOW_ON_HAND,
P_PROJECT_TEMPLATE =>:PROJECT_TEMPLATE,
P_INVOICE_MATCH_OPTION =>:INVOICE_MATCH_OPTION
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
        p_api_name        => 'ORDS-PDSCAppMaintenance',
        p_procedure_name  => 'pdsc_populate_app_maintenance',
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
