-- ORIGINAL getPDSCDeliveryTracker GET handler, captured BEFORE the PR-098 rewrite (2026-06-25).
-- Restore via ORDS.DEFINE_HANDLER(p_module_name=>'PDSC', p_pattern=>'PDSCDeliveryTracker', p_method=>'GET',
--   p_source_type=>ORDS.source_type_collection_feed, p_source=>'<below>', p_items_per_page=>25); COMMIT;
-- (Read straight from PDSC_DELIVERY_TRACKER_VW — see VIEW__PDSC_DELIVERY_TRACKER_VW.ORIGINAL.sql.)

select * from PDSC_DELIVERY_TRACKER_VW
where project_number = nvl(:p_project_number, project_number)
and po_number = NVL(po_number ,:p_po_number)
and plan_task_name = nvl(:p_task_name ,plan_task_name)
and item_number  = nvl(:p_item_num, item_number)
and PURCHASING_CATEGORY = nvl( :p_item_category,PURCHASING_CATEGORY)
and supplier = nvl( :p_supplier, supplier)
and PROJECT_OWNING_ORG = NVL(:p_project_org ,PROJECT_OWNING_ORG)
and BUSINESS_UNIT = NVL( :p_bu,BUSINESS_UNIT)
and po_number not in ('US165317')
order by po_number
