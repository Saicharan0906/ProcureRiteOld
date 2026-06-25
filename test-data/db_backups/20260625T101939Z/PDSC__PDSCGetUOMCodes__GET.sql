-- module=PDSC template=PDSCGetUOMCodes method=GET source_type=json/collection items_per_page=25
-- captured 20260625T101939Z

SELECT * FROM RITE_PDSC_UNITS_OF_MEASURE
order by UOM_CODE
