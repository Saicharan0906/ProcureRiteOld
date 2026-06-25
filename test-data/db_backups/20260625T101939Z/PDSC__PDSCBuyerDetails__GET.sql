-- module=PDSC template=PDSCBuyerDetails method=GET source_type=json/collection items_per_page=25
-- captured 20260625T101939Z

--SELECT DISTINCT buyer_name,email_address FROM RITE_PDSC_BUYER_DETAILS
--where NVL(BU_NAME,'1') = NVL2(BU_NAME,:P_BU_NAME,'1')
--Order by Buyer_name

SELECT   DISTINCT rpbd.buyer_name,
         rpbd.email_address
FROM     rite_pdsc_buyer_details rpbd
WHERE    NVL(rpbd.bu_name, '1') = NVL2(rpbd.bu_name, :P_BU_NAME, '1')
AND EXISTS  ( SELECT 1
           FROM   PDSC_USER_ROLES pur
           WHERE  pur.ATTRIBUTE1 = rpbd.ATTRIBUTE2
           AND    pur.USERNAME = :P_USERNAME
           AND    pur.SECURITY_CONTEXT = 'BUSINESS UNIT'
           )
ORDER BY rpbd.buyer_name
