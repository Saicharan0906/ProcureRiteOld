-- module=PDSC template=PDSCAppMaintenance method=GET source_type=json/collection items_per_page=25
-- captured 20260625T101939Z

select * from rite_pdsc_application_maintenance
where BUSINESS_UNIT = :business_unit

--SELECT   *
--FROM     rite_pdsc_application_maintenance rpam
--WHERE    rpam.business_unit = :business_unit 
--AND EXISTS  ( SELECT 1
--           FROM   PDSC_USER_ROLES pur
--           WHERE  pur.ATTRIBUTE1 = rpam.BUSINESS_UNIT_ID
--           AND    pur.USERNAME = :P_USERNAME
--           AND    pur.SECURITY_CONTEXT = 'BUSINESS UNIT'
--           )
