-- module=PDSC template=PDSCMaterialAlloc method=GET source_type=json/collection items_per_page=500
-- captured 20260625T120012Z

select
  execute.execute_id,
  plan.project_number plan_project_number, plan.task_number plan_task_number, plan.task_name plan_task_name,
  plan.uom plan_uom, plan.buyer plan_buyer, plan.organization_code, plan.destination_type plan_destination_type,
  atp_po.po_number,
  rcpt.receipt_number,
  atp_po.oracle_po_header_id po_header_id,
  atp_po.oracle_po_line_id po_line_id,
  oracle_po.revised_date, oracle_po.approved_date, oracle_po.closed_date, oracle_po.submit_date,
  nvl(oracle_po.item_number, execute.item_number) item_number,
  nvl(oracle_po.item_description, execute.item_desc) item_description,
  nvl(oracle_po.supplier, nvl(atp_po.supplier, execute.supplier)) supplier,
  nvl(oracle_po.supplier_site, atp_po.supplier_site) supplier_site,
  oracle_po.purchasing_category,
  nvl(oracle_po.ordered_quantity, atp_po.quantity) ordered_quantity,
  nvl(oracle_po.uom_code, execute.uom) uom_code,
  oracle_po.unit_price, oracle_po.ordered_amount,
  nvl(oracle_po.quantity_ordered, atp_po.quantity) quantity_ordered,
  oracle_po.quantity_delivered, oracle_po.quantity_billed, oracle_po.quantity_cancelled,
  oracle_po.destination_type_code, oracle_po.quantity,
  nvl(rcpt.received_quantity, oracle_po.quantity_received) quantity_received,
  oracle_po.quantity_accepted, oracle_po.quantity_rejected,
  oracle_po.shipment_num, oracle_po.quantity_shipped,
  NULL amount_received, NULL eway_bill_number, NULL packing_slip, oracle_po.comments,
  NULL receipt_source_code, NULL transaction_type_code, NULL transaction_type, NULL transaction_date,
  nvl(oracle_po.line_status, atp_po.status) line_status,
  oracle_po.line_num,
  rcpt.oracle_receipt_id
from rite_pdsc_plan_details plan
  join rite_pdsc_execute_details execute on plan.plan_id = execute.plan_id
  join rite_pdsc_po_details atp_po on atp_po.execute_id = execute.execute_id
  left join rite_pdsc_oracle_po_details oracle_po
    on oracle_po.po_header_id = atp_po.oracle_po_header_id
   and oracle_po.po_line_id = atp_po.oracle_po_line_id
  left join (
    select execute_id, po_id,
           sum(nvl(received_quantity,0)) received_quantity,
           max(receipt_number) receipt_number,
           max(oracle_receipt_id) oracle_receipt_id
    from rite_pdsc_receipt_details
    where status = 'SUCCESS'
    group by execute_id, po_id
  ) rcpt on rcpt.execute_id = execute.execute_id and rcpt.po_id = atp_po.oracle_po_header_id
where plan.project_number = :p_project_number
  and atp_po.po_number is not null
  and atp_po.po_number = nvl(:p_po_number, atp_po.po_number)
  and nvl(oracle_po.item_number, execute.item_number) = nvl(:p_item_number, nvl(oracle_po.item_number, execute.item_number))
order by atp_po.po_number, oracle_po.line_num nulls last, atp_po.oracle_po_line_id
