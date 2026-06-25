-- module=PDSC template=PDSCGetItemsMaterialAlloc method=GET source_type=json/collection items_per_page=25
-- captured 20260625T101939Z

Select distinct po.item_number from RITE_PDSC_PO_DETAILS PO, RITE_PDSC_EXECUTE_DETAILS EX
where po.execute_id = ex.execute_id
and ex.project_number = :p_project_number
and po.po_number = NVL(:p_po_number, po.po_number)
and po.po_number is not null
and po.item_number is not null
