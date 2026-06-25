-- module=PDSC template=PDSCOraclePODetails method=POST source_type=plsql/block items_per_page=None
-- captured 20260625T101939Z


begin
  delete from pdsc.rite_pdsc_oracle_po_details where po_number = :po_number and po_line_id = :po_line_id;
  insert into pdsc.rite_pdsc_oracle_po_details (
    po_pk_id, po_header_id, po_line_id, po_number, business_unit, currency_code, document_status,
    line_status, po_creation_date, approved_date, revised_date, buyer, supplier, supplier_site,
    project_number, requisition_number, project_task_number, project_task_name, project_owning_org,
    line_num, po_line, line_type, item_number, item_description, line_description, purchasing_category,
    ordered_quantity, quantity, quantity_ordered, uom, unit_price, ordered_amount, order_amount,
    total_amount, line_total, line_tax, need_by_date, promised_date, requested_ship_date,
    promised_ship_date, destination_type_code, match_option, match_appr_level, receive_close_tolerance,
    receipt_days_exception_code, days_early_receipt_allowed, days_late_receipt_allowed, quantity_received,
    quantity_accepted, quantity_rejected, linloc_qty_billed, quantity_cancelled, consignment_quantity
  ) values (
    :po_pk_id, :po_header_id, :po_line_id, :po_number, :business_unit, :currency_code, :document_status,
    :line_status, :po_creation_date, :approved_date, :revised_date, :buyer, :supplier, :supplier_site,
    :project_number, :requisition_number, :project_task_number, :project_task_name, :project_owning_org,
    :line_num, :po_line, :line_type, :item_number, :item_description, :line_description, :purchasing_category,
    :ordered_quantity, :quantity, :quantity_ordered, :uom, :unit_price, :ordered_amount, :order_amount,
    :total_amount, :line_total, :line_tax, :need_by_date, :promised_date, :requested_ship_date,
    :promised_ship_date, :destination_type_code, :match_option, :match_appr_level, :receive_close_tolerance,
    :receipt_days_exception_code, :days_early_receipt_allowed, :days_late_receipt_allowed, :quantity_received,
    :quantity_accepted, :quantity_rejected, :linloc_qty_billed, :quantity_cancelled, :consignment_quantity
  );
  commit;
end;

