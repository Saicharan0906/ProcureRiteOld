-- module=PDSC template=PDSCSupplierSiteDetails method=GET source_type=json/collection items_per_page=25
-- captured 20260625T101939Z

select distinct Vendor_site_code, SUPPLIER_EMAIL_ADDRESS from RITE_PDSC_SUPPLIER_DETAILS
where 
 vendor_name = :P_VENDOR_NAME
 order by Vendor_site_code
