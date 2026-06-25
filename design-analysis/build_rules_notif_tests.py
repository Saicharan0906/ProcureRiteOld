# -*- coding: utf-8 -*-
"""Fill genuine gaps in Rules / Notifications / Tests tied to the now-complete
Actions (47) and Fields (281) - esp. Initiate Supply Plan / Supply Plan Exceptions,
submit steps, field validations. Reads COMPLETE_v2, writes COMPLETE_v3."""
import openpyxl

IN = r"C:/Users/SaicharanVadlakonda/Downloads/ProcureRite_Requirements_Metadata_COMPLETE_v2.xlsx"
OUT = r"C:/Users/SaicharanVadlakonda/Downloads/ProcureRite_Requirements_Metadata_COMPLETE_v3.xlsx"

# Rules: rule_id, name, category, scope, trigger_point, expression, error_message, severity,
#        override_allowed, override_role, source_of_truth, test_case_required, audit_on_violation, notes
RULES = [
    ("RULE-012", "Initiate Supply Plan needs ready lines with need-by", "workflow", "Execution (PAGE-002)", "pre-action",
     "EXISTS(line WHERE status='Ready for Procurement') AND line.need_by_date IS NOT NULL",
     "Select Ready-to-Procure lines with a Need-By date before initiating the supply plan.", "blocking",
     "No", "", "Planning policy", "Yes", "Yes", "Feeds Supply Plan Exceptions (ACT-031 / INT-028)"),
    ("RULE-013", "Supplier email must be valid before send", "field", "Expedite Email (PAGE-003)", "pre-action",
     "to_address MATCHES email_format", "Enter a valid supplier email address.", "blocking",
     "No", "", "Expedite policy", "Yes", "Yes", "PII; ACT-012. Mask in non-PROD"),
    ("RULE-014", "PO Activity requires assignee and planned date", "field", "PO Activities (PAGE-003)", "pre-save",
     "activity IS NOT NULL AND activity_assignee IS NOT NULL AND planned_date IS NOT NULL",
     "Activity, Assignee and Planned Date are required.", "blocking",
     "No", "", "Expedite policy", "Yes", "No", "ACT-014"),
    ("RULE-015", "Communication note requires subject and body", "field", "Communication (PAGE-003)", "pre-save",
     "subject IS NOT NULL AND body IS NOT NULL", "Subject and Body are required for a communication.", "blocking",
     "No", "", "Expedite policy", "Yes", "No", "ACT-034 (Add Note)"),
    ("RULE-016", "Requested Delivery Date not in the past", "field", "Plan line (PAGE-001)", "on-change",
     "requested_delivery_date >= TODAY", "Requested Delivery Date cannot be in the past.", "warning",
     "Yes", "PER-002", "Business policy", "Yes", "No", ""),
    ("RULE-017", "Currency required when Planned Cost entered", "field", "Plan line (PAGE-001)", "pre-save",
     "planned_cost IS NULL OR currency_code IS NOT NULL", "Select a Currency for the Planned Cost.", "blocking",
     "No", "", "Business policy", "Yes", "No", ""),
    ("RULE-018", "Submit allowed only after document created", "workflow", "Execution (PAGE-002)", "pre-action",
     "requisition_number IS NOT NULL (for PR submit) / po_header_id IS NOT NULL (for PO submit)",
     "Create the document before submitting.", "blocking",
     "No", "", "Procurement policy", "Yes", "Yes", "ACT-029 / ACT-030"),
    ("RULE-019", "Duplicated line gets a new unique line number", "workflow", "Plan grid (PAGE-001)", "on-action",
     "duplicate.line_number = MAX(line_number)+1", "", "info",
     "No", "", "Business policy", "No", "No", "ACT-005 duplicate"),
]

# Notifications: id, trigger_event, channel, audience, template_id, priority, retry_policy,
#                escalation_rule, localization_flag, audit_required, notes
NOTIFS = [
    ("NOTIF-008", "Supply plan exception raised", "Email + In-app", "Project Manager (PER-001); Coordinator (PER-003)",
     "TPL-PR-SPX-001", "P2", "retry 2x", "escalate to PM after 1 business day", "No", "Yes",
     "Demand at risk after Initiate Supply Plan (PAGE-008)"),
    ("NOTIF-009", "Requisition / PO approval rejected", "Email + In-app", "Buyer (PER-004); Procurement Mgr (PER-002)",
     "TPL-PR-REJ-001", "P1", "retry 2x", "escalate after 4h", "No", "Yes", "Approval workflow rejection in Fusion"),
    ("NOTIF-010", "Receipt processing error", "Email + In-app", "Coordinator (PER-003); Procurement Mgr",
     "TPL-PR-RCV-ERR", "P2", "retry 2x", "escalate to support", "No", "Yes", "receivingReceiptRequests processingErrors"),
    ("NOTIF-011", "Inspection due reminder", "In-app", "Expeditor (PER-005)",
     "TPL-PR-INSP-001", "P3", "none", "", "No", "No", "Inspection-at-vendor/site date approaching (PO Activities)"),
]

# Tests: scenario_id, scenario_name, related_process_id, related_page_id, related_rule_ids,
#        preconditions, test_steps, expected_outcomes, test_type, priority, automation_candidate,
#        required_test_data, negative_case_flag, acceptance_owner, notes
TESTS = [
    ("SC-25", "Initiate Supply Plan and view exceptions", "PROC-003; PROC-010", "PAGE-002; PAGE-008", "RULE-012",
     "Ready-to-Procure lines with need-by exist",
     "1) Select ready lines 2) Actions > Initiate Supply Plan 3) Open Supply Plan Exceptions",
     "FBDI load runs; demand-at-risk lines appear on Supply Plan Exceptions with need-by vs available date",
     "Integration", "High", "Partial", "Project with short-lead item", "No", "Procurement QA",
     "Covers ACT-031 / INT-028 (was untested)"),
    ("SC-26", "Submit Requisition and Submit PO as distinct steps", "PROC-003", "PAGE-002", "RULE-018",
     "Requisition then draft PO created",
     "1) Create requisition 2) Submit requisition 3) Convert to PO 4) Submit PO",
     "Each submit succeeds only after its create; numbers stored on EXECUTE_DETAILS",
     "Functional", "Critical", "Partial", "Ready line", "No", "Procurement QA", "ACT-029 / ACT-030"),
    ("SC-27", "Add communication note vs send email", "PROC-005", "PAGE-003", "RULE-013; RULE-015",
     "PO line selected",
     "1) Add Note (subject+body) 2) Send Email (valid + invalid address)",
     "Note logged to history; email sent on valid, blocked on invalid address",
     "Functional", "High", "Partial", "PO with supplier email", "Yes", "Expedite QA", "ACT-012 / ACT-034"),
    ("SC-28", "Sync / Refresh Oracle Req & PO views", "PROC-004; PROC-008", "PAGE-009; PAGE-010", "",
     "Requisition / PO exist in Oracle",
     "1) Open Oracle Requisition view, Sync 2) Open Oracle PO view, Sync",
     "Latest Oracle status shown; 'Last Refreshed On' updates",
     "Integration", "High", "Partial", "Approved PR/PO", "No", "Platform QA", "ACT-044 / ACT-045 / INT-024"),
    ("SC-29", "Delete / Detach a plan line", "PROC-001", "PAGE-001", "",
     "Draft plan line exists",
     "1) Select a not-yet-procured line 2) Detach/Delete 3) Confirm",
     "Line removed; audit entry written; procured lines cannot be deleted",
     "Functional", "Medium", "Yes", "Draft plan", "Yes", "Planning QA", "ACT-038"),
    ("SC-30", "Field-level validation across pages", "PROC-001; PROC-005", "PAGE-001; PAGE-003",
     "RULE-003; RULE-014; RULE-016; RULE-017",
     "On relevant screens",
     "Enter qty<=0, missing currency w/ cost, past delivery date, PO activity w/o assignee/date",
     "Each invalid input is blocked/warned per its rule",
     "Negative", "High", "Yes", "n/a", "Yes", "QA Team", "Covers the new field rules"),
]

wb = openpyxl.load_workbook(IN)


def append(sheet, key0, rows):
    ws = wb[sheet]
    hrow = next(r for r in range(1, ws.max_row + 1) if str(ws.cell(r, 1).value).strip() == key0)
    ncols = max(c for c in range(1, ws.max_column + 1) if ws.cell(hrow, c).value)
    last = hrow
    for r in range(hrow + 1, ws.max_row + 1):
        if ws.cell(r, 1).value:
            last = r
    existing = {str(ws.cell(r, 1).value).strip() for r in range(hrow + 1, last + 1)}
    row = last + 1; added = 0
    for rec in rows:
        if rec[0] in existing:
            continue
        for c, val in enumerate(rec, 1):
            if c <= ncols:
                ws.cell(row, c, val)
        row += 1; added += 1
    print("%s: %d -> %d (+%d)" % (sheet, len(existing), len(existing) + added, added))


append("Rules", "rule_id", RULES)
append("Notifications", "notification_id", NOTIFS)
append("Tests", "scenario_id", TESTS)
wb.save(OUT)
print("SAVED:", OUT)
