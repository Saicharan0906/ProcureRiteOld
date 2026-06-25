-- module=PDSC template=PDSCItemOnHand method=POST source_type=plsql/block items_per_page=0
-- captured 20260625T101939Z

DECLARE
    v_num_session_id VARCHAR2(100);
    v_chr_page_name VARCHAR2(100);
    v_chr_user_name VARCHAR2(100);
    v_num_cnt number ;
BEGIN
        v_num_session_id :=owa_util.get_cgi_env('R_TRACE_ID');
        v_chr_page_name :=owa_util.get_cgi_env('R_PAGE_NAME');
        v_chr_user_name :=owa_util.get_cgi_env('R_USER_NAME');

            IF v_num_session_id IS NOT NULL THEN
                RITE_DEBUG_MESSAGES_PKG.RITE_LOG_DEBUG_MESSAGE(
                p_session_id     => v_num_session_id,
                p_user_id       => v_chr_user_name ,
                p_page_name     => v_chr_page_name,
                p_api_name      => 'ORDS-PDSCItemOnHand',
                p_procedure_name => NULL,
                p_severity_level => 'INFO' ,
                p_debug_message =>'p_item_description:' || :p_item_description ||
						' p_uom:' || :p_uom ||
						' p_total_onhand_qty:' || :p_total_onhand_qty ||
						' p_onhand_subinventory:' || :p_onhand_subinventory ||
						' p_organization_name:' || :p_organization_name ||
						' p_organization_code:' || :p_organization_code ||
						' p_item_number:' || :p_item_number ||
						' p_onhand_lot:' || :p_onhand_lot,
                p_error_code     => 'ERR-01' ,
                p_error_details  => NULL,
                p_application    => 'PDSC',
                p_record_source  => NULL,
                p_environment    => NULL ,
                p_request_id     => NULL ,
                p_created_by     => v_chr_user_name );
            END IF;

        Select count(*) into v_num_cnt from rite_pdsc_item_onhand
        where TOTAL_ONHAND_QTY=:p_total_onhand_qty
        and ORGANIZATION_CODE=:p_organization_code
        and ITEM_NUMBER=:p_item_number;

IF v_num_cnt=0 THEN

	INSERT INTO rite_pdsc_item_onhand (
		ITEM_DESCRIPTION,
		UOM,
		TOTAL_ONHAND_QTY,
		ONHAND_SUBINVENTORY,
		ORGANIZATION_NAME,
		ORGANIZATION_CODE,
		ITEM_NUMBER,
		ONHAND_LOT
	)
	VALUES (
		:p_item_description,
		:p_uom,
		:p_total_onhand_qty,
		:p_onhand_subinventory,
		:p_organization_name,
		:p_organization_code,
		:p_item_number,
		:p_onhand_lot
	);
ELSE

UPDATE rite_pdsc_item_onhand
SET
    ITEM_DESCRIPTION      = :p_item_description,
    UOM                   = :p_uom,
--    TOTAL_ONHAND_QTY      = :p_total_onhand_qty,
    ONHAND_SUBINVENTORY   = :p_onhand_subinventory,
    ORGANIZATION_NAME     = :p_organization_name,
    ONHAND_LOT            = :p_onhand_lot
WHERE
    ITEM_NUMBER      = :p_item_number
AND TOTAL_ONHAND_QTY = :p_total_onhand_qty
AND ORGANIZATION_CODE = :p_organization_code;

END IF;
COMMIT;

EXCEPTION
    WHEN OTHERS THEN
    IF v_num_session_id IS NOT NULL THEN
                RITE_DEBUG_MESSAGES_PKG.RITE_LOG_DEBUG_MESSAGE(
                p_session_id     => v_num_session_id,
                p_user_id       => v_chr_user_name ,
                p_page_name     => v_chr_page_name,
                p_api_name      => 'ORDS-PDSCItemOnHand',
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
