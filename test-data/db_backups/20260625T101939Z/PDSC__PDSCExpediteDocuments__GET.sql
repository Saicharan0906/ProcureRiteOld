-- module=PDSC template=PDSCExpediteDocuments method=GET source_type=json/collection items_per_page=25
-- captured 20260625T101939Z

select * from RITE_PDSC_expedite_documents 
where expedite_workbench_id=:expedite_workbench_id
