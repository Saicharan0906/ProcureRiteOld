-- module=PDSC template=PDSCCreateItem method=POST source_type=plsql/block items_per_page=0
-- captured 20260625T101939Z

/*
begin
test_veera_proc('Begin-');
pdsc_populate_item_details (
p_item_number => :item_number ,
p_item_desc =>:item_desc,
p_organization_code =>:organization_code,
p_organization_id =>:organization_id,
p_business_unit=>:business_unit,
p_inventory_item_id => :inventory_item_id,
p_uom =>:unit_of_measure
);
EXCEPTION
WHEN OTHERS THEN
HTP.PRN('{"status":"error","message":"' || SQLERRM || '"}');
test_veera_proc('Error in Item Creation '||SQLERRM);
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
       'ITEM_NUMBER:' || :item_number ||
       ' | ITEM_DESC:' || :item_desc ||
       ' | ORGANIZATION_CODE:' || :organization_code ||
       ' | ORGANIZATION_ID:' || :organization_id ||
       ' | BUSINESS_UNIT:' || :business_unit ||
       ' | INVENTORY_ITEM_ID:' || :inventory_item_id ||
       ' | UNIT_OF_MEASURE:' || :unit_of_measure;

    IF v_num_session_id IS NOT NULL THEN
        RITE_DEBUG_MESSAGES_PKG.RITE_LOG_DEBUG_MESSAGE(
            p_session_id      => v_num_session_id,
            p_user_id         => v_chr_user_name,
            p_page_name       => v_chr_page_name,
            p_api_name        => 'ORDS-PDSCCreateItem',
            p_procedure_name  => 'pdsc_populate_item_details',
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

    pdsc_populate_item_details (
p_item_number => :item_number ,
p_item_desc =>:item_desc,
p_organization_code =>:organization_code,
p_organization_id =>:organization_id,
p_business_unit=>:business_unit,
p_inventory_item_id => :inventory_item_id,
p_uom =>:unit_of_measure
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
        p_api_name        => 'ORDS-PDSCCreateItem',
        p_procedure_name  => 'pdsc_populate_item_details',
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
