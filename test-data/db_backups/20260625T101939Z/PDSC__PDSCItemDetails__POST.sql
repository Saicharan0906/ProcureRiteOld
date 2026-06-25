-- module=PDSC template=PDSCItemDetails method=POST source_type=plsql/block items_per_page=0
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
                p_api_name      => 'ORDS-PDSCItemDetails',
                p_procedure_name => NULL,
                p_severity_level => 'INFO' ,
                p_debug_message =>'p_item_number:' || :p_item_number ||
						' p_inventory_item_id:' || :p_inventory_item_id ||
						' p_organization_id:' || :p_organization_id ||
						' p_purchasing_item_flag:' || :p_purchasing_item_flag ||
						' p_shippable_item_flag:' || :p_shippable_item_flag ||
						' p_customer_order_flag:' || :p_customer_order_flag ||
						' p_inventory_item_flag:' || :p_inventory_item_flag ||
						' p_purchasing_enabled_flag:' || :p_purchasing_enabled_flag ||
						' p_customer_order_enabled_flag:' || :p_customer_order_enabled_flag ||
						' p_so_transactions_flag:' || :p_so_transactions_flag ||
						' p_stock_enabled_flag:' || :p_stock_enabled_flag ||
						' p_inventory_item_status_code:' || :p_inventory_item_status_code ||
						' p_inventory_planning_code:' || :p_inventory_planning_code ||
						' p_planning_make_buy_code:' || :p_planning_make_buy_code ||
						' p_description:' || :p_description ||
						' p_attribute1:' || :p_attribute1 ||
						' p_attribute2:' || :p_attribute2 ||
						' p_attribute3:' || :p_attribute3 ||
						' p_attribute4:' || :p_attribute4 ||
						' p_attribute5:' || :p_attribute5 ||
						' p_attribute6:' || :p_attribute6 ||
						' p_attribute7:' || :p_attribute7 ||
						' p_attribute8:' || :p_attribute8 ||
						' p_attribute9:' || :p_attribute9 ||
						' p_attribute10:' || :p_attribute10 ||
						' p_attribute11:' || :p_attribute11 ||
						' p_attribute12:' || :p_attribute12 ||
						' p_attribute13:' || :p_attribute13 ||
						' p_attribute14:' || :p_attribute14 ||
						' p_attribute15:' || :p_attribute15 ||
						' p_creation_date:' || :p_creation_date ||
						' p_last_update_date:' || :p_last_update_date ||
						' p_last_updated_by:' || :p_last_updated_by ||
						' p_created_by:' || :p_created_by ||
						' p_last_update_login:' || :p_last_update_login ||
						' p_full_lead_time:' || :p_full_lead_time ||
						' p_postprocessing_lead_time:' || :p_postprocessing_lead_time ||
						' p_preprocessing_lead_time:' || :p_preprocessing_lead_time ||
						' p_variable_lead_time:' || :p_variable_lead_time,
                p_error_code     => 'ERR-01' ,
                p_error_details  => NULL,
                p_application    => 'PDSC',
                p_record_source  => NULL,
                p_environment    => NULL ,
                p_request_id     => NULL ,
                p_created_by     => v_chr_user_name );
            END IF;

Select count(*) into v_num_cnt from RITE_PDSC_EGP_ITEMS
where ORGANIZATION_ID=:p_organization_id 
AND INVENTORY_ITEM_ID=:p_inventory_item_id;

IF v_num_cnt =0 THEN

        INSERT INTO RITE_PDSC_EGP_ITEMS (
			ITEM_NUMBER,
			INVENTORY_ITEM_ID,
			ORGANIZATION_ID,
			PURCHASING_ITEM_FLAG,
			SHIPPABLE_ITEM_FLAG,
			CUSTOMER_ORDER_FLAG,
			INVENTORY_ITEM_FLAG,
			PURCHASING_ENABLED_FLAG,
			CUSTOMER_ORDER_ENABLED_FLAG,
			SO_TRANSACTIONS_FLAG,
			STOCK_ENABLED_FLAG,
			INVENTORY_ITEM_STATUS_CODE,
			INVENTORY_PLANNING_CODE,
			PLANNING_MAKE_BUY_CODE,
			DESCRIPTION,
			ATTRIBUTE1,
			ATTRIBUTE2,
			ATTRIBUTE3,
			ATTRIBUTE4,
			ATTRIBUTE5,
			ATTRIBUTE6,
			ATTRIBUTE7,
			ATTRIBUTE8,
			ATTRIBUTE9,
			ATTRIBUTE10,
			ATTRIBUTE11,
			ATTRIBUTE12,
			ATTRIBUTE13,
			ATTRIBUTE14,
			ATTRIBUTE15,
			CREATION_DATE,
			LAST_UPDATE_DATE,
			LAST_UPDATED_BY,
			CREATED_BY,
			LAST_UPDATE_LOGIN,
			FULL_LEAD_TIME,
			POSTPROCESSING_LEAD_TIME,
			PREPROCESSING_LEAD_TIME,
			VARIABLE_LEAD_TIME
		)
		VALUES (
			:p_item_number,
			:p_inventory_item_id,
			:p_organization_id,
			:p_purchasing_item_flag,
			:p_shippable_item_flag,
			:p_customer_order_flag,
			:p_inventory_item_flag,
			:p_purchasing_enabled_flag,
			:p_customer_order_enabled_flag,
			:p_so_transactions_flag,
			:p_stock_enabled_flag,
			:p_inventory_item_status_code,
			:p_inventory_planning_code,
			:p_planning_make_buy_code,
			:p_description,
			:p_attribute1,
			:p_attribute2,
			:p_attribute3,
			:p_attribute4,
			:p_attribute5,
			:p_attribute6,
			:p_attribute7,
			:p_attribute8,
			:p_attribute9,
			:p_attribute10,
			:p_attribute11,
			:p_attribute12,
			:p_attribute13,
			:p_attribute14,
			:p_attribute15,
			:p_creation_date,
			:p_last_update_date,
			:p_last_updated_by,
			:p_created_by,
			:p_last_update_login,
			:p_full_lead_time,
			:p_postprocessing_lead_time,
			:p_preprocessing_lead_time,
			:p_variable_lead_time
		);

        UPDATE RITE_PDSC_EGP_ITEMS
			SET
				ITEM_NUMBER                  = :p_item_number,
				PURCHASING_ITEM_FLAG         = :p_purchasing_item_flag,
				SHIPPABLE_ITEM_FLAG          = :p_shippable_item_flag,
				CUSTOMER_ORDER_FLAG          = :p_customer_order_flag,
				INVENTORY_ITEM_FLAG          = :p_inventory_item_flag,
				PURCHASING_ENABLED_FLAG      = :p_purchasing_enabled_flag,
				CUSTOMER_ORDER_ENABLED_FLAG  = :p_customer_order_enabled_flag,
				SO_TRANSACTIONS_FLAG         = :p_so_transactions_flag,
				STOCK_ENABLED_FLAG           = :p_stock_enabled_flag,
				INVENTORY_ITEM_STATUS_CODE   = :p_inventory_item_status_code,
				INVENTORY_PLANNING_CODE      = :p_inventory_planning_code,
				PLANNING_MAKE_BUY_CODE       = :p_planning_make_buy_code,
				DESCRIPTION                  = :p_description,
				ATTRIBUTE1                   = :p_attribute1,
				ATTRIBUTE2                   = :p_attribute2,
				ATTRIBUTE3                   = :p_attribute3,
				ATTRIBUTE4                   = :p_attribute4,
				ATTRIBUTE5                   = :p_attribute5,
				ATTRIBUTE6                   = :p_attribute6,
				ATTRIBUTE7                   = :p_attribute7,
				ATTRIBUTE8                   = :p_attribute8,
				ATTRIBUTE9                   = :p_attribute9,
				ATTRIBUTE10                  = :p_attribute10,
				ATTRIBUTE11                  = :p_attribute11,
				ATTRIBUTE12                  = :p_attribute12,
				ATTRIBUTE13                  = :p_attribute13,
				ATTRIBUTE14                  = :p_attribute14,
				ATTRIBUTE15                  = :p_attribute15,
				LAST_UPDATE_DATE             = :p_last_update_date,
				LAST_UPDATED_BY              = :p_last_updated_by,
				LAST_UPDATE_LOGIN            = :p_last_update_login,
				FULL_LEAD_TIME               = :p_full_lead_time,
				POSTPROCESSING_LEAD_TIME     = :p_postprocessing_lead_time,
				PREPROCESSING_LEAD_TIME      = :p_preprocessing_lead_time,
				VARIABLE_LEAD_TIME           = :p_variable_lead_time
			WHERE
					INVENTORY_ITEM_ID = :p_inventory_item_id
					AND ORGANIZATION_ID   = :p_organization_id;
END IF;
COMMIT;

EXCEPTION
    WHEN OTHERS THEN
    IF v_num_session_id IS NOT NULL THEN
                RITE_DEBUG_MESSAGES_PKG.RITE_LOG_DEBUG_MESSAGE(
                p_session_id     => v_num_session_id,
                p_user_id       => v_chr_user_name ,
                p_page_name     => v_chr_page_name,
                p_api_name      => 'ORDS-PDSCItemDetails',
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
