-- ORIGINAL getPDSCCostTracker GET handler, captured BEFORE the PR-097 rewrite (2026-06-25).
-- Restore via ORDS.DEFINE_HANDLER(p_module_name=>'PDSC', p_pattern=>'PDSCCostTracker', p_method=>'GET',
--   p_source_type=>ORDS.source_type_collection_feed, p_source=>'<below>', p_items_per_page=>100); COMMIT;
-- (Inner-join version: dropped plan lines whose PO was not cached in oracle_po_details.)

SELECT
    plan.project_number plan_project_number,
    plan.task_number    plan_task_number,
    plan.task_name      plan_task_name,
    plan.uom            plan_uom,
    plan.buyer          plan_buyer,
    plan.planned_quantity,
    plan.planned_cost,
    oracle_po.*
FROM
    rite_pdsc_oracle_po_details oracle_po,
    rite_pdsc_plan_details      plan,
    rite_pdsc_execute_details   execute,
    rite_pdsc_po_details        atp_po
WHERE
        plan.plan_id = execute.plan_id
    AND execute.execute_id = atp_po.execute_id
    AND atp_po.po_number = oracle_po.po_number
    AND plan.project_number = nvl(:p_project_number, plan.project_number)
    AND oracle_po.po_number = nvl(:p_po_number, oracle_po.po_number)
 --  AND NVL(plan.business_unit,:p_bu) = NVL(nvl(:p_bu, plan.business_unit),1)
 AND (:p_bu IS NOT NULL OR :p_bu IS NULL )
    AND NVL(plan.enable_expediting,'N') = NVL( nvl(:p_enable_expediting, plan.enable_expediting),'N')
    AND nvl(oracle_po.item_number, 1) = nvl(:p_item_num,
                                            nvl(oracle_po.item_number, 1))
    AND oracle_po.supplier = nvl(:p_supplier, oracle_po.supplier)
    AND oracle_po.purchasing_category = nvl(:p_item_category, oracle_po.purchasing_category)
    AND oracle_po.project_task_name = nvl(:p_task_name, oracle_po.project_task_name)
    AND oracle_po.project_owning_org = nvl(:p_project_org, oracle_po.project_owning_org)
