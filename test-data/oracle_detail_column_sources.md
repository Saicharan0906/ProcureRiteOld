# Oracle detail tables — column source map (before changing the write-through)

Goal: for every column the Cost Tracker / Oracle PO / Oracle Requisition pages show, know whether it
comes from **ERP** (Fusion — what OIC used to fetch, now our direct-REST write-through), from the
**APP** (our own plan/execute data, joined in by the ORDS view — never needed OIC), or is **HYBRID**
(stored in the detail table but sourced from the app so the ORDS join/filter works).

Legend: **ERP** = Fusion REST (`purchaseOrders` / `purchaseRequisitions`) · **APP** = our DB (plan/execute/staged line) · **HYBRID** = app-sourced into the detail table for the join.

---

## A) Cost Tracker (`getPDSCCostTracker`) — joins plan→execute→po_details→ORACLE_PO_DETAILS

| Column (display) | detail/view column | Source | Comes from |
|---|---|---|---|
| Task Number | plan_task_number | **APP** | `plan_details.task_number` (view join) |
| Task Name | plan_task_name | **APP** | `plan_details.task_name` |
| Buyer | plan_buyer | **APP** | `plan_details.buyer` |
| Planned Cost | planned_cost | **APP** | `plan_details.planned_cost` |
| Planned Quantity | planned_quantity | **APP** | `plan_details.planned_quantity` |
| Item Number | item_number | **ERP** | PO line `Item` |
| Item Description | item_description | **ERP** | PO line `Description` |
| Item Category | purchasing_category | **ERP** | PO line `Category` |
| Supplier | supplier | **ERP** | PO header `Supplier` |
| PO Number | po_number | **ERP** | PO header `OrderNumber` |
| PO Creation Date | po_creation_date | **ERP** | PO header `CreationDate` |
| Status | document_status | **ERP** | PO header `Status` |
| Supplier Site | supplier_site | **ERP** | PO header `SupplierSite` |
| Line Type | line_type | **ERP** | PO line `LineType` |
| Line Status | line_status | **ERP** | PO header `Status` |
| Unit Price | unit_price | **ERP** | PO line `Price` |
| Ordered Amount | ordered_amount | **ERP** | PO line `Ordered` |
| **Tax** | line_tax | **ERP** | PO schedule **`TotalTax`** — NO OIC, NO extra call |
| **Total** | line_total | **ERP (derived)** | net + tax (`Ordered` + `TotalTax`) — *currently we store = Ordered; should be Ordered+Tax* |
| Match Option | match_option | **ERP** | PO schedule `InvoiceMatchOption` |
| Match Approval Level | match_appr_level | **ERP** | PO schedule `MatchApprovalLevelCode` |
| Ordered Quantity | ordered_quantity | **ERP** | PO line `Quantity` |
| UOM | uom | **ERP** | PO line `UOM` |
| Quantity Received | quantity_received | **ERP (receiving)** | PO schedule `QuantityReceived` — null until received |
| Quantity Accepted | quantity_accepted | **ERP (receiving)** | PO schedule `QuantityAccepted` |
| Quantity Rejected | quantity_rejected | **ERP (receiving)** | PO schedule `QuantityRejected` |
| Quantity Billed | linloc_qty_billed | **ERP (invoicing)** | PO schedule `QuantityBilled` — null until invoiced |
| Quantity Cancelled | quantity_cancelled | **ERP** | PO schedule `QuantityCancelled` |
| Consignment Quantity | consignment_quantity | **ERP** | PO (consignment) |
| *(filter only, not shown)* | project_task_name | **HYBRID** | app `plan.task_name` — MUST be non-null or Cost Tracker drops the row |
| *(filter only, not shown)* | project_owning_org | **HYBRID** | app `plan.project_owning_org` — same non-null gotcha |

## B) Oracle PO view (`getPDSCPOViewOnlyForm`) — extra columns beyond A

| Column | detail column | Source | Comes from |
|---|---|---|---|
| Requested/Promised Delivery Date | need_by_date / promised_date | **ERP** | PO schedule `RequestedDeliveryDate` / `PromisedDeliveryDate` |
| Requested/Promised Ship Date | requested_ship_date / promised_ship_date | **ERP** | PO schedule `RequestedShipDate` / `PromisedShipDate` |
| Destination Type | destination_type_code | **ERP** | PO schedule `DestinationType` |
| Receipt Close Tolerance % | receive_close_tolerance | **ERP** | PO schedule `ReceiptCloseTolerancePercent` |
| Receipt Date Exception | receipt_days_exception_code | **ERP** | PO schedule `ReceiptDateExceptionActionCode` |
| Early/Late Receipt Tolerance Days | days_early/late_receipt_allowed | **ERP** | PO schedule `Early/LateReceiptToleranceDays` |
| Requisition Number | requisition_number | **HYBRID** | app link (`rite_pdsc_po_details.requisition_number`) |

## C) Oracle Requisition view (`getPDSCPRViewOnlyForm`) — ORACLE_REQ_DETAILS

| Column | detail column | Source | Comes from |
|---|---|---|---|
| Line Number | line_number | **ERP** | req line `LineNumber` |
| Line Type | line_type | **ERP** | req line `LineType` |
| Item / Description / Revision | item_number / item_description / item_revision | **ERP** | req line `Item`/`ItemDescription`/`ItemRevision` |
| Category | category_name | **ERP** | req line `CategoryName` |
| UNSPSC | unspsc_code | **ERP** | req line (UNSPSC) |
| Quantity / UOM / Unit Price | quantity / uom_code / unit_price | **ERP** | req line `Quantity`/`UOMCode`/`UnitPrice` |
| Distribution Amount | distribution_amount | **ERP** | req distribution `Amount` |
| Line Status | line_status | **ERP** | req header `DocumentStatus` |
| Rate Type/Date/Rate | rate_type/rate_date/rate | **ERP** | req line `ConversionRateType/Date/Rate` |
| Sales Order Number | sales_order_number | **ERP** | req line |
| Created By | created_by | **HYBRID** | app preparer (or req header `CreatedBy`) |
| Need By Date | need_by_date | **ERP** | req line/distribution `RequestedDeliveryDate` |
| Supplier DUNS / Suggested Item / Ref # | supplier_duns / suggested_supplier_item_number / supplier_ref_number | **ERP** | req line |
| Deliver To Location | deliver_to_location | **HYBRID** | app set at create (or req distribution) |
| Charge Account | charge_account | **ERP** | req distribution `ChargeAccount` |
| *(join key)* | requisition_line_id | **ERP** | req line `RequisitionLineId` (matches app link `ORACLE_REQUISITION_LINE_ID`) |

## D) Delivery Tracker (`PDSC_DELIVERY_TRACKER_VW`) — same PO join, LEFT JOIN `rite_pdsc_po_additional_actions`

View = `(plan→execute→po_details→ORACLE_PO_DETAILS)` **outer-joined** to `rite_pdsc_po_additional_actions po_act` on `po_header_id`. So it adds a 4th source: **EXPEDITE** = the app's own Expedite Workbench action rows.

| Column (display) | view column | Source | Comes from |
|---|---|---|---|
| Task Number / Task Name / Buyer | plan_task_number / plan_task_name / plan_buyer | **APP** | `plan_details` (view join) |
| Item / Item Description | item_number / item_description | **ERP** | PO line `Item` / `Description` |
| Line Type / Line Status | line_type / line_status | **ERP** | PO line `LineType` / header `Status` |
| PO Number | po_number | **ERP** | PO header `OrderNumber` |
| Status | document_status | **ERP** | PO header `Status` |
| Business Unit | business_unit | **ERP** | PO header `ProcurementBU` |
| Supplier / Supplier Site | supplier / supplier_site | **ERP** | PO header `Supplier` / `SupplierSite` |
| Currency | currency_code | **ERP** | PO header `CurrencyCode` |
| PO Creation Date | po_creation_date | **ERP** | PO header `CreationDate` |
| Submit Date | submit_date | **ERP** | PO header submitted date — **GAP: not yet in our write-through** (null until mapped + submitted) |
| Approved Date | approved_date | **ERP** | PO header approved date — **GAP: not yet mapped** (null until approved) |
| Revised Date | revised_date | **ERP** | PO header revised date — **GAP: not yet mapped** |
| Requested Delivery Date | need_by_date | **ERP** | PO schedule `RequestedDeliveryDate` |
| Promised Date | promised_date | **ERP** | PO schedule `PromisedDeliveryDate` |
| Requested/Promised Ship Date | requested_ship_date / promised_ship_date | **ERP** | PO schedule `Requested/PromisedShipDate` |
| Action Details | action_details | **EXPEDITE (APP)** | `rite_pdsc_po_additional_actions` (Expedite Workbench) |
| Planned Date | planned_date | **EXPEDITE (APP)** | `rite_pdsc_po_additional_actions` |
| Assignee | assignee | **EXPEDITE (APP)** | `rite_pdsc_po_additional_actions` |
| Action Status | action_status | **EXPEDITE (APP)** | `rite_pdsc_po_additional_actions` |
| Actual Date | actual_date | **EXPEDITE (APP)** | `rite_pdsc_po_additional_actions` |
| Outcome/Remarks | outcome_remarks | **EXPEDITE (APP)** | `rite_pdsc_po_additional_actions` |

---

## Page → underlying table/view (the "all pages" index)

| Page | Reads | OIC/ERP detail dependency? |
|---|---|---|
| **Cost Tracker** | `getPDSCCostTracker` → `ORACLE_PO_DETAILS` + plan | **YES** (PO write-through) |
| **Oracle PO view** | `getPDSCPOViewOnlyForm` → `ORACLE_PO_DETAILS` + plan | **YES** (PO write-through) |
| **Oracle Requisition view** | `getPDSCPRViewOnlyForm` → `ORACLE_REQ_DETAILS` + plan | **YES** (Req write-through) |
| **Delivery Tracker** | `PDSC_DELIVERY_TRACKER_VW` → `ORACLE_PO_DETAILS` + plan + `po_additional_actions` | **YES** (PO write-through; actions are app) |
| Procurement Plan | `getPDSCPlanDetails` (app plan rows) | No — app-owned |
| Procurement Execution | `getPDSCExecuteDetails` (app) + live status by doc # | No — app-owned + live REST |
| Receiving (create) | `getPDSCMaterialAlloc` + Fusion `receivingReceiptRequests` | No — app + live REST |
| Change History | audit table | No — app-owned |
| Expedite Workbench | `rite_pdsc_po_additional_actions` etc. | No — app-owned (it WRITES the action cols above) |
| Supply Plan Exceptions | app/ORDS | No |
| `oracle_rec_details` | **no reader** | n/a — receipt detail unused |

## Overall picture

Four sources across the four ERP-fed pages:
- **APP (plan join — NEVER an OIC job):** `plan_task_number`, `plan_task_name`, `plan_buyer`, `planned_cost`, `planned_quantity` — straight from `plan_details` via the ORDS view join.
- **ERP (the OIC job → now our direct-REST write-through):** ~90% of the detail columns — item, line type, price, amount, **tax**, total, UOM, all dates, tolerances, match option, status, **received/accepted/rejected/billed/cancelled**.
- **HYBRID (app-sourced into the detail table so the join/filter works):** `project_task_name`, `project_owning_org`, `project_number`, `requisition_number`, `deliver_to_location`, `created_by`.
- **EXPEDITE (app — Delivery Tracker only):** `action_details`, `planned_date`, `assignee`, `action_status`, `actual_date`, `outcome_remarks` from `rite_pdsc_po_additional_actions` (written by the Expedite Workbench, not OIC).

### Answers to the immediate questions
- **Tax** = Fusion PO schedule `TotalTax`, fetched by direct REST in the write-through. **No OIC call, no separate tax call.** It is `0`/null until the PO is approved/taxed (US165341 is Incomplete).
- **Received / Accepted / Rejected / Billed** = Fusion PO schedule rollups — populated only after **receiving** / **invoicing** happen in Fusion. Blank now because none has occurred. A "Refresh from Fusion" re-persist pulls the current values.

### Changes to the PO write-through — DONE (PR-080), all ERP-sourced, no OIC
1. ✅ `line_total` / `total_amount` = **`ordered_amount + line_tax`** (was Ordered only).
2. ✅ `approved_date` ← `OrderDate`, `revised_date` ← `LastUpdateDate` (added 2 cols to the `PDSCOraclePODetails` handler + `persistOraclePoDetails()` + backfill). **`submit_date` is NOT exposed by `purchaseOrders` REST** — left blank (the one date only the old BIP/OIC pull had).
3. Everything else already pulls from the correct source. The **Expedite** action columns are NOT our job (the Expedite Workbench writes them). `oracle_rec_details` stays unused.
