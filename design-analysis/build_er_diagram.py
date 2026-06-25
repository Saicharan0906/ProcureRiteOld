# -*- coding: utf-8 -*-
"""Build a logical ER diagram (Mermaid + HTML) for the ProcureRite PDSC schema.
No FKs are enforced in the DB (BIP/OIC-loaded tables), so relationships are inferred
from shared key columns. Also emits a full data-dictionary Excel."""
import json

d = json.load(open("schema.json"))
COLS, PKS = d["cols"], d["pks"]


def ty(oratype):
    m = {"VARCHAR2": "string", "NVARCHAR2": "string", "CHAR": "string", "CLOB": "clob",
         "NUMBER": "number", "FLOAT": "number", "DATE": "date", "TIMESTAMP": "datetime",
         "BLOB": "blob", "RAW": "raw"}
    for k, v in m.items():
        if oratype.startswith(k):
            return v
    return oratype.lower()


# entity -> columns to SHOW on the diagram (keys + business keys), pk-flag derived from PKS
DISPLAY = {
    "RITE_PDSC_PROJECT_DETAILS": ["PROJECT_ID", "PROJECT_NUMBER", "PROJECT_NAME", "BUSINESS_UNIT_ID"],
    "RITE_PDSC_PJF_PROJECTS_ALL": ["PROJECT_ID", "PROJECT_NUMBER", "NAME", "ORG_ID"],
    "RITE_PDSC_PROJ_TASKS": ["TASK_ID", "PROJECT_ID", "TASK_NUMBER", "TASK_NAME"],
    "RITE_PDSC_TASK_DETAILS": ["TASK_ID", "PROJECT_ID", "TASK_NUMBER"],
    "RITE_PDSC_PLAN_DETAILS": ["PROJECT_NUMBER", "LINE_NUMBER", "PROJECT_ID", "TASK_ID",
                               "ITEM_NUMBER", "SUPPLIER", "BUSINESS_UNIT_ID"],
    "RITE_PDSC_PLAN_DETAILS_AUDIT": ["PROJECT_NUMBER", "LINE_NUMBER", "ITEM_NUMBER"],
    "RITE_PDSC_EXECUTE_DETAILS": ["EXECUTE_ID", "PLAN_LINE_NUMBER", "PROJECT_NUMBER",
                                  "TASK_ID", "PURCHASE_REQUISITION", "NEGOTIATION", "RECEIPT"],
    "RITE_PDSC_EXPEDITE_WORKBENCH": ["EXPEDITE_WORKBENCH_ID", "EXECUTE_ID", "PROJECT_NUMBER",
                                     "LINE_NUMBER", "EXECUTION_PROJECT_ID"],
    "RITE_PDSC_COMMUNICATION_LOG": ["EXPEDITE_WORKBENCH_ID", "EXECUTE_ID", "COMMUNICATION_METHOD"],
    "RITE_PDSC_EXPEDITE_DOCUMENTS": ["EXPEDITE_WORKBENCH_ID", "FILE_NAME"],
    "RITE_PDSC_PO_ADDITIONAL_ACTIONS": ["EXPEDITE_WORKBENCH_ID", "PO_HEADER_ID", "PO_NUMBER", "ACTIVITY"],
    "RITE_PDSC_COST_TRACKER": ["PROJECT_NUMBER", "LINE_NUMBER", "ITEM", "SUPPLIER"],
    "RITE_PDSC_DELIVERY_TRACKER": ["PROJECT_NUMBER", "EXECUTE_ID", "LINE_NUMBER", "ITEM"],
    "RITE_PDSC_MATERIAL_ALLOCATION": ["PROJECT_NUMBER", "PO_HEADER_ID", "PO_LINE_ID",
                                      "REQUISITION_NUMBER", "ITEM_NUMBER"],
    "RITE_PDSC_ORACLE_REQ_DETAILS": ["REQ_PK_ID", "REQUISITION_NUMBER", "REQUISITION_HEADER_ID",
                                     "LINE_NUMBER", "ITEM_NUMBER"],
    "RITE_PDSC_ORACLE_PO_DETAILS": ["PO_PK_ID", "PO_NUMBER", "PO_HEADER_ID", "PO_LINE_ID",
                                    "REQUISITION_NUMBER", "PROJECT_NUMBER", "ITEM_NUMBER"],
    "RITE_PDSC_ORACLE_REC_DETAILS": ["TRANSACTION_ID", "RECEIPT_NUM", "PO_HEADER_ID",
                                     "PO_LINE_ID", "PO_NUMBER", "ITEM_NUMBER"],
    "RITE_PDSC_PREP_REQ_DETAILS": ["PREP_REQ_PK_ID", "REQUISITION_NUMBER"],
    "RITE_PDSC_APPLICATION_MAINTENANCE": ["BUSINESS_UNIT_ID", "BUSINESS_UNIT"],
    # master / LOV
    "RITE_PDSC_SUPPLIER_DETAILS": ["SUPPLIER_ID", "SUPPLIER", "SUPPLIER_NUMBER"],
    "RITE_PDSC_BUYER_DETAILS": ["BUYER_ID", "BUYER", "EMAIL_ADDRESS"],
    "RITE_PDSC_EGP_ITEMS": ["INVENTORY_ITEM_ID", "ORGANIZATION_ID", "ITEM_NUMBER", "DESCRIPTION"],
    "RITE_PDSC_EGP_ITEM_CAT": ["INVENTORY_ITEM_ID", "ORGANIZATION_ID", "CATEGORY_CODE"],
    "RITE_PDSC_EXP_TYPES": ["EXPENDITURE_TYPE_ID", "EXPENDITURE_TYPE"],
    "RITE_PDSC_INV_ORG": ["ORGANIZATION_ID", "ORGANIZATION_CODE", "ORGANIZATION_NAME"],
    "RITE_PDSC_FUN_BU_DETAILS": ["BU_ID", "BU_NAME"],
    "RITE_PDSC_CURRENCY_CODE": ["CURRENCY_CODE"],
    "RITE_PDSC_UNITS_OF_MEASURE": ["UOM_CODE", "UOM"],
    "RITE_PDSC_ITEM_ONHAND": ["ITEM_NUMBER", "ORGANIZATION_CODE", "ONHAND_QUANTITY"],
    "RITE_PDSC_NEGOTIATION_TEMPLATES": ["TEMPLATE_NAME", "STYLE_NAME"],
    "RITE_PDSC_APPROVED_SUPPLIERS": ["ASL_ID", "ITEM_NUMBER", "SUPPLIER"],
}

# (left, right, cardinality, label) — left ||--o{ right
RELS = [
    ("RITE_PDSC_PJF_PROJECTS_ALL", "RITE_PDSC_PROJECT_DETAILS", "||--o{", "project_id"),
    ("RITE_PDSC_PROJECT_DETAILS", "RITE_PDSC_PROJ_TASKS", "||--o{", "project_id"),
    ("RITE_PDSC_PROJECT_DETAILS", "RITE_PDSC_PLAN_DETAILS", "||--o{", "project_number"),
    ("RITE_PDSC_PROJ_TASKS", "RITE_PDSC_PLAN_DETAILS", "||--o{", "task_id"),
    ("RITE_PDSC_EGP_ITEMS", "RITE_PDSC_PLAN_DETAILS", "||--o{", "item_number"),
    ("RITE_PDSC_SUPPLIER_DETAILS", "RITE_PDSC_PLAN_DETAILS", "||--o{", "supplier"),
    ("RITE_PDSC_BUYER_DETAILS", "RITE_PDSC_PLAN_DETAILS", "||--o{", "buyer"),
    ("RITE_PDSC_EXP_TYPES", "RITE_PDSC_PLAN_DETAILS", "||--o{", "expenditure_type"),
    ("RITE_PDSC_PLAN_DETAILS", "RITE_PDSC_PLAN_DETAILS_AUDIT", "||--o{", "project+line (history)"),
    ("RITE_PDSC_PLAN_DETAILS", "RITE_PDSC_EXECUTE_DETAILS", "||--o{", "plan_line + project"),
    ("RITE_PDSC_EXECUTE_DETAILS", "RITE_PDSC_EXPEDITE_WORKBENCH", "||--o{", "execute_id"),
    ("RITE_PDSC_EXPEDITE_WORKBENCH", "RITE_PDSC_COMMUNICATION_LOG", "||--o{", "expedite_wb_id"),
    ("RITE_PDSC_EXPEDITE_WORKBENCH", "RITE_PDSC_EXPEDITE_DOCUMENTS", "||--o{", "expedite_wb_id"),
    ("RITE_PDSC_EXPEDITE_WORKBENCH", "RITE_PDSC_PO_ADDITIONAL_ACTIONS", "||--o{", "expedite_wb_id (PO activities)"),
    ("RITE_PDSC_EXECUTE_DETAILS", "RITE_PDSC_DELIVERY_TRACKER", "||--o{", "execute_id"),
    ("RITE_PDSC_PLAN_DETAILS", "RITE_PDSC_COST_TRACKER", "||--o{", "project + line"),
    ("RITE_PDSC_EXECUTE_DETAILS", "RITE_PDSC_ORACLE_REQ_DETAILS", "}o--o{", "purchase_requisition = requisition_number"),
    ("RITE_PDSC_ORACLE_REQ_DETAILS", "RITE_PDSC_ORACLE_PO_DETAILS", "||--o{", "requisition_number"),
    ("RITE_PDSC_ORACLE_PO_DETAILS", "RITE_PDSC_ORACLE_REC_DETAILS", "||--o{", "po_header_id + po_line_id"),
    ("RITE_PDSC_ORACLE_PO_DETAILS", "RITE_PDSC_MATERIAL_ALLOCATION", "||--o{", "po_header_id / po_line_id"),
    ("RITE_PDSC_ORACLE_PO_DETAILS", "RITE_PDSC_PO_ADDITIONAL_ACTIONS", "||--o{", "po_header_id"),
    ("RITE_PDSC_FUN_BU_DETAILS", "RITE_PDSC_APPLICATION_MAINTENANCE", "||--o{", "business_unit_id"),
    ("RITE_PDSC_EGP_ITEMS", "RITE_PDSC_EGP_ITEM_CAT", "||--o{", "org + item"),
    ("RITE_PDSC_EGP_ITEMS", "RITE_PDSC_ITEM_ONHAND", "||--o{", "item_number"),
]

SHORT = lambda t: t  # use the FULL actual table names (e.g. RITE_PDSC_PLAN_DETAILS)


def colmap(t):
    return {c["c"]: c for c in COLS.get(t, [])}


# ----- Mermaid -----
# table -> (group, short-purpose-for-box, full-purpose-for-guide)
PURPOSE = {
    "RITE_PDSC_PJF_PROJECTS_ALL": ("Project & task", "all Fusion projects (LOV)", "Full list of Fusion projects synced into ATP - the master catalog the Project-Number LOV picks from."),
    "RITE_PDSC_PROJECT_DETAILS": ("Project & task", "active project headers", "The few projects actually worked in ProcureRite (BU, org, manager, dates). Drives the project banner."),
    "RITE_PDSC_PROJ_TASKS": ("Project & task", "project tasks (LOV)", "Every project task from Fusion - source for the Task-Number LOV on the plan."),
    "RITE_PDSC_TASK_DETAILS": ("Project & task", "task attributes (LOV)", "Expanded task list / attributes. Same role: task lookups."),
    "RITE_PDSC_PLAN_DETAILS": ("Core flow", "the plan lines (heart)", "THE heart of the app: one row per plan line (project, task, item, qty, cost, supplier, need-by, Ready-for-Procurement). Written by the Project Procurement Plan screen."),
    "RITE_PDSC_PLAN_DETAILS_AUDIT": ("Core flow", "plan-line history", "Snapshot of each plan line on every edit - powers the Change History screen."),
    "RITE_PDSC_EXECUTE_DETAILS": ("Core flow", "plan line -> purchasing", "One row per plan line pushed to purchasing; links it to the resulting Requisition / Negotiation / Receipt. Drives Procurement Execution."),
    "RITE_PDSC_EXPEDITE_WORKBENCH": ("Core flow", "PO lines being chased", "One row per PO line being expedited (drawings, dates, hold status). Drives the Expedite Workbench; tied to a plan line via EXECUTE_ID."),
    "RITE_PDSC_COMMUNICATION_LOG": ("Expedite children", "supplier emails/notes", "Communication History - every email/note exchanged with the supplier for a PO line."),
    "RITE_PDSC_EXPEDITE_DOCUMENTS": ("Expedite children", "expedite attachments", "Attachments (drawings/specs) uploaded against an expedite line."),
    "RITE_PDSC_PO_ADDITIONAL_ACTIONS": ("Expedite children", "PO Activities checklist", "PO Activities milestones (Required At Site, Inspection...) with assignee/planned/actual dates; also links to the PO via PO_HEADER_ID."),
    "RITE_PDSC_COST_TRACKER": ("Dashboards", "planned vs actual cost", "Pre-built planned-vs-actual cost rows for the Cost Tracker dashboard."),
    "RITE_PDSC_DELIVERY_TRACKER": ("Dashboards", "planned vs actual dates", "Planned/promised/actual delivery dates per PO for the Delivery Tracker. Linked by EXECUTE_ID."),
    "RITE_PDSC_MATERIAL_ALLOCATION": ("Dashboards", "receiving allocation", "Links a PO + requisition to what's being received - used by the Receiving screen."),
    "RITE_PDSC_ORACLE_REQ_DETAILS": ("Oracle cache (synced)", "copy of Oracle reqs", "Local copy of each Purchase Requisition in Oracle. Read by Oracle Requisition Details; filled on Sync/Refresh ERP."),
    "RITE_PDSC_ORACLE_PO_DETAILS": ("Oracle cache (synced)", "copy of Oracle POs", "Local copy of each Purchase Order (header+lines). Read by Oracle PO Details, Cost & Delivery trackers. Linked to req by REQUISITION_NUMBER."),
    "RITE_PDSC_ORACLE_REC_DETAILS": ("Oracle cache (synced)", "copy of Oracle receipts", "Local copy of Receipts from Oracle, linked to the PO by PO_HEADER_ID/PO_LINE_ID."),
    "RITE_PDSC_PREP_REQ_DETAILS": ("Oracle cache (synced)", "preparer/requester", "Preparer/Requester info used when raising a requisition during execution."),
    "RITE_PDSC_APPLICATION_MAINTENANCE": ("Config", "Admin settings per BU", "The Admin screen settings, one row per Business Unit (defaults for PR/PO/Receipt/RFQ, toggles, Oracle URL)."),
    "RITE_PDSC_SUPPLIER_DETAILS": ("Master / LOV", "supplier list", "Supplier list (Supplier LOV on plan/execution)."),
    "RITE_PDSC_APPROVED_SUPPLIERS": ("Master / LOV", "approved suppliers/item", "Approved suppliers per item, used for negotiations / sourcing."),
    "RITE_PDSC_BUYER_DETAILS": ("Master / LOV", "buyers (LOV)", "Buyers / procurement agents (Buyer LOV + email)."),
    "RITE_PDSC_EGP_ITEMS": ("Master / LOV", "item master (LOV)", "The item master - source for the Item-Number LOV."),
    "RITE_PDSC_EGP_ITEM_CAT": ("Master / LOV", "item->category (LOV)", "Item-to-category mapping (Item Category LOV)."),
    "RITE_PDSC_EXP_TYPES": ("Master / LOV", "expenditure types", "Expenditure types - project costing classification on the plan."),
    "RITE_PDSC_INV_ORG": ("Master / LOV", "inventory orgs (LOV)", "Inventory organizations (Inventory-Org LOV)."),
    "RITE_PDSC_FUN_BU_DETAILS": ("Master / LOV", "business units (LOV)", "Business units (BU LOV)."),
    "RITE_PDSC_CURRENCY_CODE": ("Master / LOV", "currencies (LOV)", "Currency codes (Currency LOV)."),
    "RITE_PDSC_UNITS_OF_MEASURE": ("Master / LOV", "units of measure (LOV)", "Units of measure (UOM LOV, esp. Item Creation)."),
    "RITE_PDSC_ITEM_ONHAND": ("Master / LOV", "on-hand stock", "On-hand stock per item/org (the optional on-hand column)."),
    "RITE_PDSC_NEGOTIATION_TEMPLATES": ("Master / LOV", "RFQ templates", "RFQ / negotiation templates used when creating a Negotiation."),
}

# table -> (source-tag, loaded-by detail, VBCS screen(s) that use it)
META = {
    "RITE_PDSC_PJF_PROJECTS_ALL": ("BIP", "BIP PDSC_POPULATE_PROJECTS (on-demand)", "All pages (Project LOV)"),
    "RITE_PDSC_PROJECT_DETAILS": ("BIP", "BIP PDSC_POPULATE_PROJ_DETAILS (on-demand)", "All pages (project banner)"),
    "RITE_PDSC_PROJ_TASKS": ("BIP", "BIP PDSC_POPULATE_PROJ_TASKS (on-demand)", "Plan, Execution, Delivery, Expedite (Task LOV)"),
    "RITE_PDSC_TASK_DETAILS": ("BIP", "BIP PDSC_POPULATE_TASKS (on-demand)", "Plan, Delivery (Task LOV)"),
    "RITE_PDSC_PLAN_DETAILS": ("APP", "ProcureRite (ORDS PDSCPlanDetails)", "Project Procurement Plan (read by Cost/Delivery/Execution)"),
    "RITE_PDSC_PLAN_DETAILS_AUDIT": ("APP", "ProcureRite (auto audit)", "Change History"),
    "RITE_PDSC_EXECUTE_DETAILS": ("APP", "ProcureRite (ORDS PDSCExecuteDetails)", "Procurement Execution"),
    "RITE_PDSC_EXPEDITE_WORKBENCH": ("APP", "ProcureRite (ORDS PDSCExpediteWorkbench)", "Expedite Workbench"),
    "RITE_PDSC_COMMUNICATION_LOG": ("APP", "ProcureRite (ORDS PDSCCommunicationLog)", "Expedite Workbench - Communication History"),
    "RITE_PDSC_EXPEDITE_DOCUMENTS": ("APP", "ProcureRite (ORDS PDSCExpediteDocuments)", "Expedite Workbench - Documents"),
    "RITE_PDSC_PO_ADDITIONAL_ACTIONS": ("APP", "ProcureRite (ORDS PDSCPOAdditonalDetails)", "Expedite Workbench - PO Activities"),
    "RITE_PDSC_COST_TRACKER": ("APP", "ProcureRite (derived/ORDS PDSCCostTracker)", "Cost Tracker"),
    "RITE_PDSC_DELIVERY_TRACKER": ("APP", "ProcureRite (derived/ORDS PDSCDeliveryTracker)", "Delivery Tracker"),
    "RITE_PDSC_MATERIAL_ALLOCATION": ("OIC", "OIC sync + PDSCMaterialAlloc", "Receiving (Material Trial Allocation)"),
    "RITE_PDSC_ORACLE_REQ_DETAILS": ("OIC", "OIC PDSC_REQ_PO_REC_DETAILS (Refresh ERP/Sync)", "Oracle Requisition Details, Procurement Execution"),
    "RITE_PDSC_ORACLE_PO_DETAILS": ("OIC", "OIC PDSC_REQ_PO_REC_DETAILS / PDSC_POPULATE_PO_DETAILS", "Oracle PO Details, Cost & Delivery Tracker, Execution"),
    "RITE_PDSC_ORACLE_REC_DETAILS": ("OIC", "OIC PDSC_REQ_PO_REC_DETAILS (Sync)", "Receiving, Oracle receipt view"),
    "RITE_PDSC_PREP_REQ_DETAILS": ("OIC", "OIC PDSC_REQ_PO_REC_DETAILS (Prep/Requester)", "Procurement Execution (raise PR)"),
    "RITE_PDSC_APPLICATION_MAINTENANCE": ("APP", "ProcureRite (ORDS PDSCAppMaintenance)", "Admin (defaults used by Execution)"),
    "RITE_PDSC_SUPPLIER_DETAILS": ("BIP", "BIP PDSC_POPULATE_SUPPLIERS (on-demand)", "Plan, Cost (Supplier LOV)"),
    "RITE_PDSC_APPROVED_SUPPLIERS": ("BIP", "BIP Approved_Suppliers (scheduled)", "Procurement Execution (Negotiation)"),
    "RITE_PDSC_BUYER_DETAILS": ("BIP", "BIP PDSC_POPULATE_BUYER (scheduled)", "Plan, Procurement Execution (Buyer LOV)"),
    "RITE_PDSC_EGP_ITEMS": ("BIP", "BIP PDSC_POPULATE_EGP_ITEMS (on-demand)", "Plan, Receiving (Item LOV)"),
    "RITE_PDSC_EGP_ITEM_CAT": ("BIP", "BIP PDSC_POPULATE_EGP_ITEM_CAT (on-demand)", "Plan, Cost (Item Category LOV)"),
    "RITE_PDSC_EXP_TYPES": ("BIP", "BIP PDSC_POPULATE_EXPENDITURE_TYPE (scheduled)", "Plan (Expenditure Type LOV)"),
    "RITE_PDSC_INV_ORG": ("BIP", "BIP PDSC_POPULATE_INV_ORG (scheduled)", "Plan, Item Creation (Inv Org LOV)"),
    "RITE_PDSC_FUN_BU_DETAILS": ("BIP", "BIP BU details", "Plan, Admin, Item Creation (BU LOV)"),
    "RITE_PDSC_CURRENCY_CODE": ("BIP", "BIP PDSC_POPULATE_CURRENCY_CODE (scheduled)", "Plan (Currency LOV)"),
    "RITE_PDSC_UNITS_OF_MEASURE": ("BIP", "BIP UOM populate", "Item Creation, Plan (UOM LOV)"),
    "RITE_PDSC_ITEM_ONHAND": ("BIP", "BIP PDSC_ITEM_ONHAND (scheduled)", "Plan, Procurement Execution (On-hand)"),
    "RITE_PDSC_NEGOTIATION_TEMPLATES": ("BIP", "BIP negotiation templates", "Procurement Execution (Negotiation)"),
}

lines = ["erDiagram"]
for t in DISPLAY:
    cm = colmap(t)
    pk = set(PKS.get(t, []))
    lines.append("  %s {" % SHORT(t))
    shown = [c for c in DISPLAY[t] if c in cm] or [x["c"] for x in COLS.get(t, [])[:4]]
    short = PURPOSE.get(t, ("", "", ""))[1]
    tag = META.get(t, ("", "", ""))[0]
    box_note = ("[%s] %s" % (tag, short)).strip() if (tag or short) else ""
    for i, c in enumerate(shown):
        info = cm.get(c, {"t": "VARCHAR2"})
        mark = "PK" if c in pk else "FK"
        # attach source-tag + short purpose as a comment on the first attribute so it shows inside the box
        cmt = ' "%s"' % box_note if (i == 0 and box_note) else ""
        lines.append('    %s %s %s%s' % (ty(info["t"]), c, mark, cmt))
    lines.append("  }")
for a, b, card, lab in RELS:
    lines.append('  %s %s %s : "%s"' % (SHORT(a), card, SHORT(b), lab))
mmd = "\n".join(lines)
open("ProcureRite_ER.mmd", "w", encoding="utf-8").write(mmd)

# ----- self-contained HTML (mermaid via CDN, with zoom buttons) -----
html = """<!doctype html><html><head><meta charset="utf-8">
<title>ProcureRite PDSC - ER Diagram</title>
<script src="https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.min.js"></script>
<style>
 body{font-family:Segoe UI,Arial,sans-serif;margin:0;background:#f2f5f6;color:#26323c}
 header{background:#2E4D4F;color:#fff;padding:12px 18px}
 header h1{margin:0;font-size:18px} header p{margin:4px 0 0;font-size:12px;color:#d7e3e5}
 #bar{padding:8px 18px;background:#fff;border-bottom:1px solid #d9dee3}
 button{background:#2E4D4F;color:#fff;border:0;border-radius:5px;padding:6px 12px;margin-right:6px;cursor:pointer}
 #wrap{overflow:auto;height:calc(100vh - 110px)}
 #dia{transform-origin:0 0;padding:18px}
 .note{font-size:12px;color:#55626d}
</style></head><body>
<header><h1>ProcureRite &mdash; PDSC schema ER diagram (logical)</h1>
<p>Tables loaded by OIC+BIP have no DB-enforced foreign keys; relationships below are logical, inferred from shared key columns. PK = primary key, FK = join key.</p></header>
<div id="bar">
 <button onclick="z(0.1)">Zoom +</button><button onclick="z(-0.1)">Zoom &minus;</button>
 <button onclick="r()">Reset</button>
 <span class="note">Scroll to pan. Right-click the diagram &rarr; Save image, or open the .mmd in mermaid.live to export SVG/PNG.</span>
</div>
<div id="wrap"><div id="dia"><pre class="mermaid">
__MMD__
</pre></div></div>
<section id="guide">
 <h2>Table guide &mdash; what each table is for, where it comes from, which screen uses it</h2>
 <p class="leg"><b>Source tag</b> (also shown inside each box):
 <span class="tag bip">BIP</span> master/reference data loaded from Oracle Fusion by a BI&nbsp;Publisher report + OIC job (cached for speed) &nbsp;|&nbsp;
 <span class="tag oic">OIC</span> live Oracle requisition/PO/receipt data synced on demand by the &lsquo;Refresh ERP / Sync&rsquo; flow &nbsp;|&nbsp;
 <span class="tag app">APP</span> ProcureRite&rsquo;s own data, written by the screen via ORDS.</p>
 __GUIDE__
</section>
<script>
 mermaid.initialize({startOnLoad:true, er:{useMaxWidth:false}});
 let s=1; const d=document.getElementById('dia');
 function z(x){s=Math.max(0.3,s+x); d.style.transform='scale('+s+')';}
 function r(){s=1; d.style.transform='scale(1)';}
</script></body></html>"""

# build grouped guide HTML
ORDER = ["Project & task", "Core flow", "Expedite children", "Dashboards",
         "Oracle cache (synced)", "Master / LOV", "Config"]
counts = d["counts"]
TAGCLASS = {"BIP": "bip", "OIC": "oic", "APP": "app"}
guide = []
for g in ORDER:
    rows = ""
    for t in DISPLAY:
        if PURPOSE.get(t, (None,))[0] == g:
            full = PURPOSE[t][2]
            tag, loadedby, screens = META.get(t, ("", "", ""))
            tagspan = '<span class="tag %s">%s</span>' % (TAGCLASS.get(tag, ""), tag) if tag else ""
            rows += ('<tr><td class="tn">%s</td><td class="rc">%s</td><td>%s %s</td>'
                     '<td class="src">%s</td><td class="scr">%s</td></tr>') % (
                t, counts.get(t, ""), tagspan, full, loadedby, screens)
    if rows:
        guide.append('<h3>%s</h3><table><tr><th>Table</th><th>Rows</th><th>What it is for</th>'
                     '<th>Loaded by (BIP/OIC/App)</th><th>VBCS screen(s)</th></tr>%s</table>' % (g, rows))
html = html.replace("__GUIDE__", "\n".join(guide))
html = html.replace("#wrap{overflow:auto;height:calc(100vh - 110px)}",
                    "#wrap{overflow:auto;max-height:62vh;border-bottom:2px solid #2E4D4F}\n"
                    " #guide{padding:14px 22px} #guide h2{color:#2E4D4F}\n"
                    " .leg{font-size:12px;color:#26323c;background:#fff;border:1px solid #d9dee3;border-radius:6px;padding:8px 10px}\n"
                    " .tag{display:inline-block;color:#fff;font-weight:bold;font-size:11px;border-radius:4px;padding:1px 6px;margin-right:3px}\n"
                    " .tag.bip{background:#9A5200} .tag.oic{background:#1A4F8A} .tag.app{background:#15683A}\n"
                    " #guide h3{color:#2E4D4F;margin:16px 0 4px;border-left:4px solid #2E4D4F;padding-left:8px}\n"
                    " #guide table{border-collapse:collapse;width:100%;font-size:12.5px;margin-bottom:6px}\n"
                    " #guide th{background:#2E4D4F;color:#fff;text-align:left;padding:5px 8px}\n"
                    " #guide td{border:1px solid #d9dee3;padding:5px 8px;vertical-align:top}\n"
                    " #guide td.tn{font-family:Consolas,monospace;font-weight:bold;white-space:nowrap}\n"
                    " #guide td.rc{text-align:right;color:#55626d;white-space:nowrap}\n"
                    " #guide td.src{color:#55626d} #guide td.scr{color:#26323c}")
html = html.replace("__MMD__", mmd)
open(r"C:/Users/SaicharanVadlakonda/Downloads/ProcureRite_ER_Diagram.html", "w", encoding="utf-8").write(html)

# ----- full data dictionary Excel (all real tables) -----
try:
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment
    from openpyxl.utils import get_column_letter
    wb = Workbook(); ws = wb.active; ws.title = "Data Dictionary"
    heads = ["Table", "Rows", "#", "Column", "Type", "Len", "Null?", "PK"]
    for c, h in enumerate(heads, 1):
        cell = ws.cell(1, c, h); cell.font = Font(bold=True, color="FFFFFFFF"); cell.fill = PatternFill("solid", fgColor="FF2E4D4F")
    skip = ("EMP", "DEPT", "ABC", "TEST_", "DBTOOLS", "TABLE_DDLS", "_BKP", "TEST_VEERA", "RITE_DEBUG")
    rel = [t for t in sorted(COLS) if (t.startswith("RITE_PDSC") or t.startswith("RITE_PO") or t.startswith("PDSC_"))
           and not any(t.startswith(s) or s in t for s in skip)]
    r = 2
    for t in rel:
        pk = set(PKS.get(t, [])); cnt = d["counts"].get(t, "")
        for i, c in enumerate(COLS[t], 1):
            ws.cell(r, 1, t); ws.cell(r, 2, cnt); ws.cell(r, 3, i)
            ws.cell(r, 4, c["c"]); ws.cell(r, 5, c["t"]); ws.cell(r, 6, c["len"])
            ws.cell(r, 7, "Y" if c["null"] == "Y" else "N")
            ws.cell(r, 8, "PK" if c["c"] in pk else "")
            r += 1
    for i, w in enumerate([34, 8, 5, 34, 12, 7, 7, 6], 1):
        ws.column_dimensions[get_column_letter(i)].width = w
    ws.freeze_panes = "A2"; ws.auto_filter.ref = "A1:H%d" % (r - 1)
    wb.save(r := r"C:/Users/SaicharanVadlakonda/Downloads/ProcureRite_Data_Dictionary.xlsx")
    print("SAVED data dictionary:", r)
except Exception as e:
    print("WARN dict:", e)

print("SAVED ER:", "ProcureRite_ER.mmd", "+ C:/Users/.../Downloads/ProcureRite_ER_Diagram.html")
print("entities:", len(DISPLAY), "relationships:", len(RELS))
