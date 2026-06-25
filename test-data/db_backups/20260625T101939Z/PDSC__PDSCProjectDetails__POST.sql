-- module=PDSC template=PDSCProjectDetails method=POST source_type=plsql/block items_per_page=0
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
                p_api_name      => 'ORDS-PDSCProjectDetails',
                p_procedure_name => NULL,
                p_severity_level => 'INFO' ,
                p_debug_message =>'p_project_id:' || :p_project_id ||
						' p_project_name:' || :p_project_name ||
						' p_project_status_code:' || :p_project_status_code ||
						' p_org_id:' || :p_org_id ||
						' p_project_currency_code:' || :p_project_currency_code ||
						' p_project_category:' || :p_project_category ||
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
						' p_project_number:' || :p_project_number ||
						' p_carrying_out_organization_id:' || :p_carrying_out_organization_id ||
						' p_project_end_date:' || :p_project_end_date ||
						' p_project_start_date:' || :p_project_start_date,
                p_error_code     => 'ERR-01' ,
                p_error_details  => NULL,
                p_application    => 'PDSC',
                p_record_source  => NULL,
                p_environment    => NULL ,
                p_request_id     => NULL ,
                p_created_by     => v_chr_user_name );
            END IF;

SELECT COUNT(*) INTO v_num_cnt FROM RITE_PDSC_PJF_PROJECTS_ALL
WHERE PROJECT_ID =:p_project_id;

    IF v_num_cnt=0 THEN

			INSERT INTO RITE_PDSC_PJF_PROJECTS_ALL (
					PROJECT_ID,
					PROJECT_NAME,
					PROJECT_STATUS_CODE,
					ORG_ID,
					PROJECT_CURRENCY_CODE,
					PROJECT_CATEGORY,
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
					PROJECT_NUMBER,
					CARRYING_OUT_ORGANIZATION_ID,
					PROJECT_END_DATE,
					PROJECT_START_DATE
				)
				VALUES (
					:p_project_id,
					:p_project_name,
					:p_project_status_code,
					:p_org_id,
					:p_project_currency_code,
					:p_project_category,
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
                    SYSDATE,
					:p_last_update_date,
					:p_last_updated_by,
					:p_created_by,
					:p_last_update_login,
					:p_project_number,
					:p_carrying_out_organization_id,
					:p_project_end_date,
					:p_project_start_date
				);

			ELSE

		UPDATE RITE_PDSC_PJF_PROJECTS_ALL
			SET
				PROJECT_NAME                   = :p_project_name,
				PROJECT_STATUS_CODE             = :p_project_status_code,
				ORG_ID                          = :p_org_id,
				PROJECT_CURRENCY_CODE           = :p_project_currency_code,
				PROJECT_CATEGORY                = :p_project_category,
				ATTRIBUTE1                      = :p_attribute1,
				ATTRIBUTE2                      = :p_attribute2,
				ATTRIBUTE3                      = :p_attribute3,
				ATTRIBUTE4                      = :p_attribute4,
				ATTRIBUTE5                      = :p_attribute5,
				ATTRIBUTE6                      = :p_attribute6,
				ATTRIBUTE7                      = :p_attribute7,
				ATTRIBUTE8                      = :p_attribute8,
				ATTRIBUTE9                      = :p_attribute9,
				ATTRIBUTE10                     = :p_attribute10,
				ATTRIBUTE11                     = :p_attribute11,
				ATTRIBUTE12                     = :p_attribute12,
				ATTRIBUTE13                     = :p_attribute13,
				ATTRIBUTE14                     = :p_attribute14,
				ATTRIBUTE15                     = :p_attribute15,
				LAST_UPDATE_DATE                =  SYSDATE,
				LAST_UPDATED_BY                 = :p_last_updated_by,
				LAST_UPDATE_LOGIN               = :p_last_update_login,
				PROJECT_NUMBER                  = :p_project_number,
				CARRYING_OUT_ORGANIZATION_ID    = :p_carrying_out_organization_id,
				PROJECT_END_DATE                = :p_project_end_date,
				PROJECT_START_DATE              = :p_project_start_date
			WHERE
				PROJECT_ID = :p_project_id;
    END IF;
    COMMIT;

EXCEPTION
    WHEN OTHERS THEN
    IF v_num_session_id IS NOT NULL THEN
                RITE_DEBUG_MESSAGES_PKG.RITE_LOG_DEBUG_MESSAGE(
                p_session_id     => v_num_session_id,
                p_user_id       => v_chr_user_name ,
                p_page_name     => v_chr_page_name,
                p_api_name      => 'ORDS-PDSCProjectDetails',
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
