-- getPDSCCostTracker ORDS handler (module PDSC / template PDSCCostTracker / GET) — PR-097.
--
-- WHY THIS SHAPE:
--   The old handler INNER-joined plan->execute->rite_pdsc_po_details(atp)->rite_pdsc_oracle_po_details
--   by po_number, so a plan line only appeared if its PO was already cached in oracle_po_details.
--   Multi-line PO US165369 (4 of PAITEST001's 5 lines) was never cached -> 4 lines vanished, and the
--   po_number-only join was cartesian for multi-line POs.
--
--   Now: DRIVE from plan JOIN execute (every line), LEFT JOIN atp by execute_id, LEFT JOIN oracle_po
--   LINE-LEVEL on oracle_po_line_id = po_line_id (no cartesian). Display fields come from plan/execute
--   so lines show even with no PO; actuals come from oracle_po when cached. po_line_id/po_header_id are
--   exposed so refreshFusionChain can match Fusion lines by POLineId.
--
--   Bind is :P_PROJECT_NUMBER (UPPERCASE) — ORDS.DEFINE_HANDLER wipes the explicit param map and
--   auto-binds query params to SQL binds CASE-SENSITIVELY (PR-076); the URI param is P_PROJECT_NUMBER.
--
-- Apply with ORDS.DEFINE_HANDLER(p_module_name=>'PDSC', p_pattern=>'PDSCCostTracker', p_method=>'GET',
--   p_source_type=>ORDS.source_type_collection_feed, p_source=>'<below>', p_items_per_page=>100); COMMIT;

SELECT
    plan.project_number            plan_project_number,
    plan.business_unit             business_unit,
    plan.task_number               plan_task_number,
    plan.task_name                 plan_task_name,
    execute.item_number            item_number,
    execute.item_desc              item_description,
    execute.item_category          purchasing_category,
    nvl(oracle_po.supplier, execute.supplier) supplier,
    plan.buyer                     plan_buyer,
    atp_po.po_number               po_number,
    atp_po.oracle_po_line_id       po_line_id,
    atp_po.oracle_po_header_id     po_header_id,
    oracle_po.po_creation_date     po_creation_date,
    nvl(oracle_po.document_status, atp_po.status) document_status,
    oracle_po.supplier_site        supplier_site,
    nvl(oracle_po.line_type, execute.line_type) line_type,
    nvl(oracle_po.line_status, atp_po.status)   line_status,
    oracle_po.unit_price           unit_price,
    oracle_po.ordered_amount       ordered_amount,
    oracle_po.line_tax             line_tax,
    oracle_po.line_total           line_total,
    oracle_po.match_option         match_option,
    oracle_po.match_appr_level     match_appr_level,
    plan.planned_cost              planned_cost,
    plan.planned_quantity          planned_quantity,
    nvl(oracle_po.ordered_quantity, atp_po.quantity) ordered_quantity,
    nvl(oracle_po.uom, execute.uom) uom,
    -- Received / Accepted come from OUR receipt table (what we actually received), summed per line —
    -- authoritative + immediate; Fusion's schedule QuantityReceived lags. PR-104.
    nvl(rcpt.received_quantity, oracle_po.quantity_received) quantity_received,
    nvl(rcpt.received_quantity, oracle_po.quantity_accepted) quantity_accepted,
    oracle_po.quantity_rejected    quantity_rejected,
    oracle_po.linloc_qty_billed    linloc_qty_billed,
    oracle_po.quantity_cancelled   quantity_cancelled,
    oracle_po.consignment_quantity consignment_quantity,
    rcpt.receipt_number            receipt_number,
    execute.execute_id             execute_id
FROM
    rite_pdsc_plan_details          plan
    JOIN      rite_pdsc_execute_details   execute   ON plan.plan_id = execute.plan_id
    LEFT JOIN rite_pdsc_po_details        atp_po    ON atp_po.execute_id = execute.execute_id
    LEFT JOIN rite_pdsc_oracle_po_details oracle_po ON oracle_po.po_line_id = atp_po.oracle_po_line_id
    LEFT JOIN (
      select execute_id, po_id,
             sum(nvl(received_quantity,0)) received_quantity,
             listagg(receipt_number, ', ') within group (order by pdsc_receipt_id) receipt_number
      from rite_pdsc_receipt_details
      where status = 'SUCCESS' and receipt_number is not null
      group by execute_id, po_id
    ) rcpt ON rcpt.execute_id = execute.execute_id AND rcpt.po_id = atp_po.oracle_po_header_id
WHERE
        plan.project_number = nvl(:P_PROJECT_NUMBER, plan.project_number)
    AND (:p_po_number IS NULL OR atp_po.po_number = :p_po_number)
    AND (:p_bu IS NULL OR plan.business_unit = :p_bu)
    AND NVL(plan.enable_expediting,'N') = NVL(nvl(:p_enable_expediting, plan.enable_expediting),'N')
    AND (:p_item_num IS NULL OR execute.item_number = :p_item_num)
    AND (:p_supplier IS NULL OR nvl(oracle_po.supplier, execute.supplier) = :p_supplier)
    AND (:p_item_category IS NULL OR execute.item_category = :p_item_category)
    AND (:p_task_name IS NULL OR execute.task_name = :p_task_name)
    AND (:p_project_org IS NULL OR oracle_po.project_owning_org = :p_project_org)
ORDER BY plan.task_number, execute.execute_id
