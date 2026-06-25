-- module=PDSC template=PDSCCostTrackerSupplierLOV method=GET source_type=json/collection items_per_page=25
-- captured 20260625T101939Z

select distinct RDOPD.SUPPLIER from RITE_PDSC_ORACLE_PO_DETAILS RDOPD 
where PDSC_USER_ACCESS(
        :P_USERNAME,
        'BUSINESS UNIT',
        TO_CHAR(RDOPD.BUSINESS_UNIT),
        null
    ) = 'YES'
order by 1
