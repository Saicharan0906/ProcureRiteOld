-- module=PDSC template=PDSCCostTrackerItemCatLOV method=GET source_type=json/collection items_per_page=25
-- captured 20260625T101939Z

select distinct PURCHASING_CATEGORY from RITE_PDSC_ORACLE_PO_DETAILS RPOPD
WHERE PURCHASING_CATEGORY IS NOT NULL
AND PDSC_USER_ACCESS(
        :P_USERNAME,
        'BUSINESS UNIT',
        TO_CHAR(RPOPD.BUSINESS_UNIT),
        null
    ) = 'YES'
order by 1
