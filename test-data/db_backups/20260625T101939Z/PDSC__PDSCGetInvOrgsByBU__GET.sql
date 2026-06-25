-- module=PDSC template=PDSCGetInvOrgsByBU method=GET source_type=json/collection items_per_page=25
-- captured 20260625T101939Z

--select * from RITE_PDSC_INV_ORGS
--where business_unit_name = :p_business_unit_name
--order by organization_name

SELECT   *
FROM     rite_pdsc_inv_orgs rpi
WHERE    business_unit_name = :p_business_unit_name
AND EXISTS  ( SELECT 1
           FROM   PDSC_USER_ROLES pur
           WHERE  rpi.BUSINESS_UNIT_ID =  pur.ATTRIBUTE1
           AND    pur.USERNAME = :P_USERNAME
           AND    pur.SECURITY_CONTEXT = 'BUSINESS UNIT'
           )
ORDER BY organization_name
