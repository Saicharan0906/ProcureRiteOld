-- module=PDSC template=PDSCPOAdditonalDetails method=GET source_type=json/collection items_per_page=25
-- captured 20260625T101939Z

Select * from rite_pdsc_po_additional_actions
where EXPEDITE_WORKBENCH_ID =:p_expedite_workbench_id
