-- module=PDSC template=PDSCMaterialAlloc method=GET source_type=json/collection items_per_page=25
-- captured 20260625T111248Z

select execute.execute_id, 
plan.project_number plan_project_number,plan.task_number plan_task_number, plan.task_name plan_task_name, plan.uom plan_uom, plan.buyer plan_buyer ,
plan.organization_code,plan.destination_type plan_destination_type,
oracle_po.PO_NUMBER,NULL RECEIPT_NUM,oracle_po.PO_HEADER_ID,oracle_po.PO_LINE_ID,oracle_po.REVISED_DATE,oracle_po.APPROVED_DATE,
oracle_po.CLOSED_DATE,oracle_po.SUBMIT_DATE,oracle_po.ITEM_NUMBER,oracle_po.ITEM_DESCRIPTION
,oracle_po.SUPPLIER,oracle_po.SUPPLIER_SITE,oracle_po.PURCHASING_CATEGORY,oracle_po.ORDERED_QUANTITY,oracle_po.UOM_CODE,
oracle_po.UNIT_PRICE,oracle_po.ORDERED_AMOUNT,oracle_po.QUANTITY_ORDERED,oracle_po.QUANTITY_DELIVERED,oracle_po.QUANTITY_BILLED
,oracle_po.QUANTITY_CANCELLED,oracle_po.DESTINATION_TYPE_CODE,oracle_po.QUANTITY,oracle_po.QUANTITY_RECEIVED,
oracle_po.QUANTITY_ACCEPTED,oracle_po.QUANTITY_REJECTED,oracle_po.SHIPMENT_NUM,oracle_po.QUANTITY_SHIPPED
,NULL AMOUNT_RECEIVED,NULL EWAY_BILL_NUMBER,NULL PACKING_SLIP,COMMENTS,NULL RECEIPT_SOURCE_CODE,NULL TRANSACTION_TYPE_CODE,NULL TRANSACTION_TYPE,
NULL TRANSACTION_DATE , oracle_po.LINE_STATUS   ,oracle_po.line_num                                                                                                           
from
RITE_PDSC_ORACLE_PO_DETAILS oracle_po, 
RITE_PDSC_PLAN_DETAILS plan,
RITE_PDSC_EXECUTE_DETAILS execute,
RITE_PDSC_PO_DETAILS atp_po
where 1=1
and plan.plan_id = execute.plan_id
and execute.execute_id = atp_po.execute_id
and atp_po.oracle_po_header_id =  oracle_po.po_header_id
and atp_po.oracle_po_line_id =  oracle_po.po_line_id
and atp_po.po_number =  oracle_po.po_number
and plan.project_number =:p_project_number
and oracle_po.po_number = NVL(:p_po_number,oracle_po.po_number)
and (oracle_po.item_number = nvl(:p_item_number, oracle_po.item_number) or oracle_po.item_number is null)
order by oracle_po.PO_NUMBER,oracle_po.line_num
