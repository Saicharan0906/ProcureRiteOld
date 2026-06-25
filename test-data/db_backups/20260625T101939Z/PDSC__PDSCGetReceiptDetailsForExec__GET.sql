-- module=PDSC template=PDSCGetReceiptDetailsForExec method=GET source_type=json/collection items_per_page=200
-- captured 20260625T101939Z

SELECT * from RITE_PDSC_RECEIPT_DETAILS
where execute_id= :p_execute_id
and po_id= :p_po_header_id
