-- getPDSCDeliveryTracker ORDS handler (module PDSC / template PDSCDeliveryTracker / GET) — PR-098.
--
-- WHY: the old GET read `select * from PDSC_DELIVERY_TRACKER_VW`, whose subquery INNER-joined
--   plan->execute->atp_po->oracle_po and joined oracle_po by PO-NUMBER (not line-level). Same defect
--   as the old Cost Tracker (PR-097): uncached POs were dropped, and multi-line POs attached the wrong
--   oracle line. (The app ALSO collapsed the result to 1 row because it deduped fetchAll by a
--   non-existent `delivery_id` column — fixed separately in filterChain.js.)
--
--   Now: drive from plan JOIN execute, INNER JOIN atp_po (delivery = PO lines), LEFT JOIN oracle_po
--   LINE-LEVEL on oracle_po_line_id = po_line_id (no cartesian, uncached POs still listed), LEFT JOIN
--   po_additional_actions by header. One row per PO line. Bind :P_PROJECT_NUMBER uppercase (PR-076).
--
-- Apply: ORDS.DEFINE_HANDLER(p_module_name=>'PDSC', p_pattern=>'PDSCDeliveryTracker', p_method=>'GET',
--   p_source_type=>ORDS.source_type_collection_feed, p_source=>'<below>', p_items_per_page=>500); COMMIT;

SELECT
    plan.project_number            plan_project_number,
    plan.task_number               plan_task_number,
    plan.task_name                 plan_task_name,
    plan.buyer                     plan_buyer,
    plan.business_unit             business_unit,
    execute.item_number            item_number,
    execute.item_desc              item_description,
    atp_po.po_number               po_number,
    atp_po.oracle_po_line_id       po_line_id,
    atp_po.oracle_po_header_id     po_header_id,
    nvl(oracle_po.line_type, execute.line_type) line_type,
    nvl(oracle_po.line_status, atp_po.status)   line_status,
    nvl(oracle_po.document_status, atp_po.status) document_status,
    nvl(oracle_po.supplier, execute.supplier)   supplier,
    oracle_po.supplier_site        supplier_site,
    oracle_po.currency_code        currency_code,
    oracle_po.po_creation_date     po_creation_date,
    oracle_po.submit_date          submit_date,
    oracle_po.approved_date        approved_date,
    oracle_po.revised_date         revised_date,
    oracle_po.need_by_date         need_by_date,
    oracle_po.promised_date        promised_date,
    oracle_po.requested_ship_date  requested_ship_date,
    oracle_po.promised_ship_date   promised_ship_date,
    po_act.action_details          action_details,
    po_act.planned_date            planned_date,
    po_act.assignee                assignee,
    po_act.status                  action_status,
    po_act.actual_date             actual_date,
    po_act.outcome_remarks         outcome_remarks,
    execute.execute_id             execute_id
FROM
    rite_pdsc_plan_details          plan
    JOIN      rite_pdsc_execute_details        execute  ON plan.plan_id = execute.plan_id
    JOIN      rite_pdsc_po_details             atp_po   ON atp_po.execute_id = execute.execute_id
    LEFT JOIN rite_pdsc_oracle_po_details      oracle_po ON oracle_po.po_line_id = atp_po.oracle_po_line_id
    LEFT JOIN rite_pdsc_po_additional_actions  po_act   ON po_act.po_header_id = atp_po.oracle_po_header_id
WHERE
        plan.project_number = nvl(:P_PROJECT_NUMBER, plan.project_number)
    AND atp_po.po_number IS NOT NULL
    AND nvl(atp_po.po_number,'X') <> 'US165317'
    AND (:p_po_number IS NULL OR atp_po.po_number = :p_po_number)
    AND (:p_task_name IS NULL OR plan.task_name = :p_task_name)
    AND (:p_item_num IS NULL OR execute.item_number = :p_item_num)
    AND (:p_item_category IS NULL OR execute.item_category = :p_item_category)
    AND (:p_supplier IS NULL OR nvl(oracle_po.supplier, execute.supplier) = :p_supplier)
    AND (:p_project_org IS NULL OR oracle_po.project_owning_org = :p_project_org)
    AND (:p_bu IS NULL OR plan.business_unit = :p_bu)
ORDER BY plan.task_number, execute.execute_id, atp_po.po_number
