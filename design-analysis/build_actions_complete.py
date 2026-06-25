# -*- coding: utf-8 -*-
"""Complete the Actions tab: the pack had 27 actions but the live app has more.
Appends the missing actions (Initiate Supply Plan, Submit PR/PO, Add Note, Sync,
Delete line, Gantt, Search actions, Reset) to the COMPLETE metadata workbook."""
import openpyxl

IN = r"C:/Users/SaicharanVadlakonda/Downloads/ProcureRite_Requirements_Metadata_COMPLETE.xlsx"
F = r"C:/Users/SaicharanVadlakonda/Downloads/ProcureRite_Requirements_Metadata_COMPLETE_v2.xlsx"

# columns order in Actions sheet:
# action_id, action_name, action_type, invoking_page, invoking_persona, preconditions,
# input_fields, backend_service_ref, outcome_type, success_message, failure_message,
# idempotency_required, approval_required, audit_required, retry_allowed, rollback_behavior, notes
NEW = [
    ("ACT-028", "Search Execution", "UI_BACKEND", "PAGE-002", "PER-002; PER-004", "Project selected",
     "projectNumber; filters", "INT-002", "data_load", "Execution lines loaded", "Search failed. Ref: {traceId}",
     "No", "No", "No", "Yes", "", "Loads Ready-to-Procure lines (getPDSCExecuteDetails)"),
    ("ACT-029", "Submit Requisition", "UI_BACKEND", "PAGE-002", "PER-002; PER-004", "Requisition created",
     "requisition", "INT-015", "integration", "Requisition submitted for approval", "Submit failed",
     "Yes", "Yes", "Yes", "Yes", "No submit", "action/submitRequisition (separate from create)"),
    ("ACT-030", "Submit Purchase Order", "UI_BACKEND", "PAGE-002", "PER-002; PER-004", "Draft PO exists",
     "po", "INT-016", "integration", "PO submitted", "Submit failed",
     "Yes", "Yes", "Yes", "Yes", "No submit", "draftPurchaseOrders action/submit"),
    ("ACT-031", "Initiate Supply Plan", "UI_BACKEND", "PAGE-002", "PER-001; PER-002", "Ready-to-Procure lines exist",
     "project demand (item, qty, org, need-by)", "INT-028", "integration", "Supply plan initiated", "Initiation failed",
     "Yes", "No", "Yes", "Yes", "", "OIC FORECAST_FBDI_INT -> feeds Supply Plan Exceptions (PAGE-008)"),
    ("ACT-032", "Create Negotiation from Template", "UI_BACKEND", "PAGE-002", "PER-002", "Template + suppliers + items",
     "template; suppliers; items", "INT-017", "integration", "Negotiation created", "Negotiation failed",
     "Yes", "Yes", "Yes", "Yes", "No negotiation", "CreateNegotiationFromTemplate + PATCH supplierNegotiations"),
    ("ACT-033", "Search Expedite", "UI_BACKEND", "PAGE-003", "PER-005; PER-002", "Project selected",
     "projectNumber; assignee; filters", "INT-003", "data_load", "PO schedules loaded", "Search failed",
     "No", "No", "No", "Yes", "", "getPDSCExpediteWorkbench"),
    ("ACT-034", "Add Communication Note", "UI_BACKEND", "PAGE-003", "PER-005", "PO line selected",
     "method; subject; body", "INT-003", "state_change", "Note added to history", "Save failed",
     "Yes", "No", "Yes", "Yes", "Revert", "postPDSCCommunicationLog (Notes vs Email)"),
    ("ACT-035", "View Documents", "UI_BACKEND", "PAGE-003", "PER-005", "PO line selected",
     "-", "INT-018", "data_load", "Documents listed", "Load failed",
     "No", "No", "No", "Yes", "", "getPDSCExpediteDocuments"),
    ("ACT-036", "Create Execution Project", "UI_BACKEND", "PAGE-003", "PER-002", "PO exists; default template set",
     "template", "INT-016", "integration", "Execution project created", "Creation failed",
     "Yes", "Yes", "Yes", "Yes", "No project", "Creates execution project from configured template"),
    ("ACT-037", "Save Expedite Line", "UI_BACKEND", "PAGE-003", "PER-005", "Line edited",
     "drawings/dates/inspection fields", "INT-003", "state_change", "Expedite line saved", "Save failed",
     "Yes", "No", "Yes", "Yes", "Revert", "postPDSCExpediteWorkbench"),
    ("ACT-038", "Delete / Detach Plan Line", "UI_BACKEND", "PAGE-001", "PER-001", "Line selected; not yet procured",
     "line", "INT-014", "state_change", "Line removed", "Delete failed",
     "Yes", "No", "Yes", "Yes", "Revert", "deletePDSCPlanDetails"),
    ("ACT-039", "View Gantt", "UI", "PAGE-001", "PER-001; PER-003", "Lines exist",
     "-", "None (client)", "ui_update", "Gantt timeline shown", "-",
     "No", "No", "No", "No", "", "Graphical plan timeline"),
    ("ACT-040", "Graphical Filter (pie)", "UI", "PAGE-001", "PER-001; PER-003", "Lines exist",
     "category / status", "None (client)", "ui_update", "Grid filtered", "-",
     "No", "No", "No", "No", "", "Pie-chart status/category filters"),
    ("ACT-041", "Check Item On-hand", "UI_BACKEND", "PAGE-001", "PER-001; PER-003", "Item selected",
     "item; organization", "INT-011", "data_load", "On-hand shown", "Load failed",
     "No", "No", "No", "Yes", "", "getPDSCItemOnHand (OIC/ORDS + BIP)"),
    ("ACT-042", "Search Delivery Tracker", "UI_BACKEND", "PAGE-005", "PER-001; PER-002", "Project selected",
     "filters", "INT-005", "data_load", "Delivery rows loaded", "Search failed",
     "No", "No", "No", "Yes", "", "getPDSCDeliveryTracker"),
    ("ACT-043", "Search Receiving", "UI_BACKEND", "PAGE-006", "PER-003; PER-002", "Project / PO selected",
     "projectNumber; poNumber; item", "INT-006", "data_load", "Pending receipts loaded", "Search failed",
     "No", "No", "No", "Yes", "", "getPDSCMaterialAlloc"),
    ("ACT-044", "Sync / Refresh Requisition", "UI_BACKEND", "PAGE-009", "PER-001; PER-002", "Requisition exists",
     "requisition", "INT-024", "integration", "Requisition refreshed from Oracle", "Refresh failed",
     "Yes", "No", "Yes", "Yes", "", "OIC sync into ORACLE_REQ_DETAILS"),
    ("ACT-045", "Sync / Refresh PO", "UI_BACKEND", "PAGE-010", "PER-001; PER-002", "PO exists",
     "poNumber", "INT-024", "integration", "PO refreshed from Oracle", "Refresh failed",
     "Yes", "No", "Yes", "Yes", "", "OIC sync into ORACLE_PO_DETAILS"),
    ("ACT-046", "Search Application Maintenance", "UI_BACKEND", "PAGE-011", "PER-006", "Admin role; BU selected",
     "businessUnit", "INT-025", "data_load", "Defaults loaded", "Load failed",
     "No", "No", "No", "Yes", "", "getPDSCAppMaintenance"),
    ("ACT-047", "Reset Item Form", "UI", "PAGE-012", "PER-001; PER-006", "-",
     "-", "None (client)", "ui_update", "Form cleared", "-",
     "No", "No", "No", "No", "", "Resets the Item Creation form"),
]

wb = openpyxl.load_workbook(IN)
ws = wb["Actions"]
# find header row
hrow = next(r for r in range(1, ws.max_row + 1) if str(ws.cell(r, 1).value).strip() == "action_id")
ncols = max(c for c in range(1, ws.max_column + 1) if ws.cell(hrow, c).value)
# last existing data row
last = hrow
for r in range(hrow + 1, ws.max_row + 1):
    if ws.cell(r, 1).value:
        last = r
existing = {str(ws.cell(r, 1).value).strip() for r in range(hrow + 1, last + 1)}
row = last + 1
added = 0
for rec in NEW:
    if rec[0] in existing:
        continue
    for c, val in enumerate(rec, 1):
        if c <= ncols:
            ws.cell(row, c, val)
    row += 1
    added += 1

wb.save(F)
print("SAVED:", F)
print("actions before:", len(existing), "added:", added, "total:", len(existing) + added)
