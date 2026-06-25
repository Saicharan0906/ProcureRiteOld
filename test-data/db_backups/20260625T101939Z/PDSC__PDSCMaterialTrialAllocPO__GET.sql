-- module=PDSC template=PDSCMaterialTrialAllocPO method=GET source_type=json/collection items_per_page=25
-- captured 20260625T101939Z

select distinct PO_NUMBER from RITE_PDSC_PO_DETAILS PO, RITE_PDSC_EXECUTE_DETAILS EX
where po.execute_id = ex.execute_id
and ex.project_number = :project_number
and po_number is not null
order by 1
