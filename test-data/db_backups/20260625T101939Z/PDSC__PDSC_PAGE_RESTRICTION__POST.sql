-- module=PDSC template=PDSC_PAGE_RESTRICTION method=POST source_type=plsql/block items_per_page=0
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
                p_api_name      => 'ORDS-PDSC_PAGE_RESTRICTION',
                p_procedure_name => NULL,
                p_severity_level => 'INFO' ,
                p_debug_message =>'p_security_context_value:' || :p_security_context_value ||
								' p_job_role_name:' || :p_job_role_name ||
								' p_username:' || :p_username ||
								' p_is_data_access_active:' || :p_is_data_access_active ||
								' p_security_context:' || :p_security_context ||
								' p_privilege_name:' || :p_privilege_name ||
								' p_userjobroles_pk:' || :p_userjobroles_pk ||
								' p_email_address:' || :p_email_address ||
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
								' p_attribute15:' || :p_attribute15,
                p_error_code     => 'ERR-01' ,
                p_error_details  => NULL,
                p_application    => 'PDSC',
                p_record_source  => NULL,
                p_environment    => NULL ,
                p_request_id     => NULL ,
                p_created_by     => v_chr_user_name );
            END IF;

SELECT COUNT(*) INTO v_num_cnt FROM PDSC_USER_ROLES
WHERE USERJOBROLES_PK=:p_userjobroles_pk ;

IF v_num_cnt =0 THEN

		INSERT INTO PDSC_USER_ROLES (
				SECURITY_CONTEXT_VALUE,
				JOB_ROLE_NAME,
				USERNAME,
				IS_DATA_ACCESS_ACTIVE,
				SECURITY_CONTEXT,
				PRIVILEGE_NAME,
				USERJOBROLES_PK,
				EMAIL_ADDRESS,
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
				ATTRIBUTE15
			)
			VALUES (
				:p_security_context_value,
				:p_job_role_name,
				:p_username,
				:p_is_data_access_active,
				:p_security_context,
				:p_privilege_name,
				:p_userjobroles_pk,
				:p_email_address,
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
				:p_attribute15
			);
ELSE
		UPDATE PDSC_USER_ROLES
			SET
				SECURITY_CONTEXT_VALUE  = :p_security_context_value,
				JOB_ROLE_NAME           = :p_job_role_name,
				USERNAME                = :p_username,
				IS_DATA_ACCESS_ACTIVE   = :p_is_data_access_active,
				SECURITY_CONTEXT        = :p_security_context,
				PRIVILEGE_NAME          = :p_privilege_name,
				EMAIL_ADDRESS           = :p_email_address,
				ATTRIBUTE1              = :p_attribute1,
				ATTRIBUTE2              = :p_attribute2,
				ATTRIBUTE3              = :p_attribute3,
				ATTRIBUTE4              = :p_attribute4,
				ATTRIBUTE5              = :p_attribute5,
				ATTRIBUTE6              = :p_attribute6,
				ATTRIBUTE7              = :p_attribute7,
				ATTRIBUTE8              = :p_attribute8,
				ATTRIBUTE9              = :p_attribute9,
				ATTRIBUTE10             = :p_attribute10,
				ATTRIBUTE11             = :p_attribute11,
				ATTRIBUTE12             = :p_attribute12,
				ATTRIBUTE13             = :p_attribute13,
				ATTRIBUTE14             = :p_attribute14,
				ATTRIBUTE15             = :p_attribute15
			WHERE
				USERJOBROLES_PK = :p_userjobroles_pk;
END IF;
COMMIT;

EXCEPTION
    WHEN OTHERS THEN
    IF v_num_session_id IS NOT NULL THEN
                RITE_DEBUG_MESSAGES_PKG.RITE_LOG_DEBUG_MESSAGE(
                p_session_id     => v_num_session_id,
                p_user_id       => v_chr_user_name ,
                p_page_name     => v_chr_page_name,
                p_api_name      => 'ORDS-PDSC_PAGE_RESTRICTION',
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
