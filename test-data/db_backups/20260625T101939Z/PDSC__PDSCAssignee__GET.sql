-- module=PDSC template=PDSCAssignee method=GET source_type=json/collection items_per_page=25
-- captured 20260625T101939Z

Select distinct Assignee from rite_pdsc_po_additional_actions
where Assignee is not null
