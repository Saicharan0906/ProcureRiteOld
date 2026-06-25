-- module=PDSC template=PDSCTaskDetails method=POST source_type=plsql/block items_per_page=0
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
                p_api_name      => 'ORDS-PDSCTaskDetails',
                p_procedure_name => NULL,
                p_severity_level => 'INFO' ,
                p_debug_message =>'p_project_id:' || :p_project_id ||
					' p_task_id:' || :p_task_id ||
					' p_task_number:' || :p_task_number ||
					' p_task_name:' || :p_task_name ||
					' p_top_task_id:' || :p_top_task_id ||
					' p_parent_task_id:' || :p_parent_task_id ||
					' p_carrying_out_organization_id:' || :p_carrying_out_organization_id ||
					' p_chargeable_flag:' || :p_chargeable_flag ||
					' p_billable_flag:' || :p_billable_flag ||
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
					' p_start_date:' || :p_start_date ||
					' p_end_date:' || :p_end_date,
                p_error_code     => 'ERR-01' ,
                p_error_details  => NULL,
                p_application    => 'PDSC',
                p_record_source  => NULL,
                p_environment    => NULL ,
                p_request_id     => NULL ,
                p_created_by     => v_chr_user_name );
            END IF;

SELECT COUNT(*) INTO v_num_cnt FROM RITE_PDSC_TASK_DETAILS
WHERE TASK_ID = :p_task_id;

IF v_num_cnt=0 THEN

		INSERT INTO RITE_PDSC_TASK_DETAILS (
				PROJECT_ID,
				TASK_ID,
				TASK_NUMBER,
				TASK_NAME,
				TOP_TASK_ID,
				PARENT_TASK_ID,
				CARRYING_OUT_ORGANIZATION_ID,
				CHARGEABLE_FLAG,
				BILLABLE_FLAG,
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
				START_DATE,
				END_DATE
			)
			VALUES (
				:p_project_id,
				:p_task_id,
				:p_task_number,
				:p_task_name,
				:p_top_task_id,
				:p_parent_task_id,
				:p_carrying_out_organization_id,
				:p_chargeable_flag,
				:p_billable_flag,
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
				:p_start_date,
				:p_end_date
			);

ELSE

    UPDATE RITE_PDSC_TASK_DETAILS
		SET
		PROJECT_ID                     = :p_project_id,
		TASK_NUMBER                    = :p_task_number,
		TASK_NAME                      = :p_task_name,
		TOP_TASK_ID                    = :p_top_task_id,
		PARENT_TASK_ID                 = :p_parent_task_id,
		CARRYING_OUT_ORGANIZATION_ID   = :p_carrying_out_organization_id,
		CHARGEABLE_FLAG                = :p_chargeable_flag,
		BILLABLE_FLAG                  = :p_billable_flag,
		ATTRIBUTE1                     = :p_attribute1,
		ATTRIBUTE2                     = :p_attribute2,
		ATTRIBUTE3                     = :p_attribute3,
		ATTRIBUTE4                     = :p_attribute4,
		ATTRIBUTE5                     = :p_attribute5,
		ATTRIBUTE6                     = :p_attribute6,
		ATTRIBUTE7                     = :p_attribute7,
		ATTRIBUTE8                     = :p_attribute8,
		ATTRIBUTE9                     = :p_attribute9,
		ATTRIBUTE10                    = :p_attribute10,
		ATTRIBUTE11                    = :p_attribute11,
		ATTRIBUTE12                    = :p_attribute12,
		ATTRIBUTE13                    = :p_attribute13,
		ATTRIBUTE14                    = :p_attribute14,
		ATTRIBUTE15                    = :p_attribute15,
        --CREATION_DATE                  = :p_creation_date,
		LAST_UPDATE_DATE               = :p_last_update_date,
		LAST_UPDATED_BY                = :p_last_updated_by,
		LAST_UPDATE_LOGIN              = :p_last_update_login,
		START_DATE                     = :p_start_date,
		END_DATE                       = :p_end_date
		WHERE
			   TASK_ID = :p_task_id;
END IF;
COMMIT;

EXCEPTION
    WHEN OTHERS THEN
    IF v_num_session_id IS NOT NULL THEN
                RITE_DEBUG_MESSAGES_PKG.RITE_LOG_DEBUG_MESSAGE(
                p_session_id     => v_num_session_id,
                p_user_id       => v_chr_user_name ,
                p_page_name     => v_chr_page_name,
                p_api_name      => 'ORDS-PDSCTaskDetails',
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
