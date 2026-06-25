-- module=PDSC template=PDSCPreparerRequesterDetails method=GET source_type=json/collection items_per_page=25
-- captured 20260625T101939Z

--select distinct person_name, person_id from RITE_PDSC_PREP_REQ_DETAILS 
--where proc_bu =:BU_NAME
--order by 1

SELECT   DISTINCT rprd.person_name,
         rprd.person_id
FROM     rite_pdsc_prep_req_details rprd
WHERE    rprd.proc_bu = :BU_NAME     
AND EXISTS  ( SELECT 1
           FROM   PDSC_USER_ROLES pur
           WHERE  pur.ATTRIBUTE1 = rprd.PRC_BU_ID
           AND    pur.USERNAME = :P_USERNAME
           AND    pur.SECURITY_CONTEXT = 'BUSINESS UNIT'
           )
ORDER BY 1
