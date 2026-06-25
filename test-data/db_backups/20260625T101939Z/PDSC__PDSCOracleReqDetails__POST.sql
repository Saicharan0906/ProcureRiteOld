-- module=PDSC template=PDSCOracleReqDetails method=POST source_type=plsql/block items_per_page=None
-- captured 20260625T101939Z


begin
  delete from pdsc.rite_pdsc_oracle_req_details where requisition_line_id = :requisition_line_id;
  insert into pdsc.rite_pdsc_oracle_req_details (
    req_pk_id, requisition_header_id, requisition_line_id, requisition_number, document_status,
    line_status, description, created_by, creation_date, submission_date, category_name, line_type,
    line_number, item_number, item_description, item_id, uom_code, unit_price, quantity, currency_code,
    currency_unit_price, rate_type, rate_date, rate, need_by_date, distribution_amount,
    distribution_number, charge_account, deliver_to_location
  ) values (
    :req_pk_id, :requisition_header_id, :requisition_line_id, :requisition_number, :document_status,
    :line_status, :description, :created_by, :creation_date, :submission_date, :category_name, :line_type,
    :line_number, :item_number, :item_description, :item_id, :uom_code, :unit_price, :quantity, :currency_code,
    :currency_unit_price, :rate_type, :rate_date, :rate, :need_by_date, :distribution_amount,
    :distribution_number, :charge_account, :deliver_to_location
  );
  commit;
end;

