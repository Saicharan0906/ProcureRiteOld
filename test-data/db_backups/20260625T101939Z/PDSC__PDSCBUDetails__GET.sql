-- module=PDSC template=PDSCBUDetails method=GET source_type=json/collection items_per_page=600
-- captured 20260625T101939Z

select rpfbd.* from RITE_PDSC_FUN_BU_DETAILS rpfbd
order by BU_NAME
