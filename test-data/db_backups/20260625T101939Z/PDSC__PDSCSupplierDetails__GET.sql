-- module=PDSC template=PDSCSupplierDetails method=GET source_type=json/collection items_per_page=25
-- captured 20260625T101939Z

--select distinct vendor_number , vendor_name from RITE_PDSC_SUPPLIER_DETAILS
--order by vendor_name


SELECT   DISTINCT vendor_number,
         vendor_name
FROM     rite_pdsc_supplier_details rpsd
where 1=1
AND EXISTS  ( SELECT 1
           FROM   PDSC_USER_ROLES pur
           WHERE  pur.ATTRIBUTE1 = rpsd.ATTRIBUTE2
           AND    pur.USERNAME = :P_USERNAME
           AND    pur.SECURITY_CONTEXT = 'BUSINESS UNIT'
           )
ORDER BY vendor_name
