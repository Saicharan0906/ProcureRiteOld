-- module=PDSC template=PDSCGetPODetailsForExec method=GET source_type=json/collection items_per_page=1000
-- captured 20260625T101939Z

--select distinct RPPD.EXECUTE_ID,RPPD.PLAN_ID,RPPD.PO_ID,RPPD.PO_NUMBER,RPPD.ITEM_NUMBER,RPPD.QUANTITY,RPPD.ERROR_DETAILS,RPPD.NEED_BY_DATE,RPOPD.DOCUMENT_STATUS status,
--NVL(RPOPD.SUPPLIER,RPPD.SUPPLIER) SUPPLIER, NVL(RPOPD.SUPPLIER_SITE,RPPD.SUPPLIER_SITE)  SUPPLIER_SITE, RPOPD.PO_HEADER_ID,
--Planned_qty,remaining_qty,total_ordered_quantity from 
--RITE_PDSC_PO_DETAILS RPPD,
--RITE_PDSC_ORACLE_PO_DETAILS RPOPD
--where RPPD.po_number=RPOPD.po_number(+)
--AND RPPD.execute_id = :p_execute_id
--order by RPPD.po_id asc

SELECT   DISTINCT rppd.execute_id,
         rppd.plan_id,
         rppd.po_id,
         rppd.po_number,
         rppd.item_number,
         rppd.quantity,
         rppd.error_details,
         rppd.need_by_date,
         rpopd.document_status status,
         NVL(rpopd.supplier, rppd.supplier) supplier,
         NVL(rpopd.supplier_site, rppd.supplier_site) supplier_site,
         rpopd.po_header_id,
         planned_qty,
         remaining_qty,
         total_ordered_quantity
FROM     rite_pdsc_po_details rppd,
         rite_pdsc_oracle_po_details rpopd
WHERE    rppd.po_number = rpopd.po_number(+)
AND      rppd.execute_id = :p_execute_id
ORDER BY rppd.po_id asc
