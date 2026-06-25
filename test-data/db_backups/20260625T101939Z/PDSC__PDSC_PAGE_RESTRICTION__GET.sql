-- module=PDSC template=PDSC_PAGE_RESTRICTION method=GET source_type=json/collection items_per_page=25
-- captured 20260625T101939Z

SELECT
    :P_USERNAME AS username,
    CASE
        WHEN EXISTS (
            SELECT 1
            FROM PDSC_USER_ROLES r
            WHERE upper(r.username) = upper(:P_USERNAME)
              AND r.security_context = 'BUSINESS UNIT'
              AND r.job_role_name = 'ProcureRite Manager'
        ) THEN 'M'

        WHEN EXISTS (
            SELECT 1
            FROM PDSC_USER_ROLES r
            WHERE upper(r.username) = upper(:P_USERNAME)
              AND r.security_context = 'BUSINESS UNIT'
              AND r.job_role_name = 'ProcureRite User'
        ) THEN 'U'

        ELSE 'N'
    END AS access_flag
FROM dual
