-- module=PDSC template=PDSCSupplierEmail method=GET source_type=json/collection items_per_page=25
-- captured 20260625T101939Z

--select distinct SUPPLIER_EMAIL_ADDRESS from RITE_PDSC_SUPPLIER_DETAILS
--where vendor_number =:p_vendor_number
--and SUPPLIER_EMAIL_ADDRESS is not null

SELECT   DISTINCT supplier_email_address
FROM     rite_pdsc_supplier_details rpsd
WHERE    vendor_number = :p_vendor_number
AND      supplier_email_address IS NOT NULL
AND EXISTS  ( SELECT 1
           FROM   PDSC_USER_ROLES pur
           WHERE  pur.ATTRIBUTE1 = rpsd.ATTRIBUTE2
           AND    pur.USERNAME = :P_USERNAME
           AND    pur.SECURITY_CONTEXT = 'BUSINESS UNIT'
           )
