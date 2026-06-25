# -*- coding: utf-8 -*-
"""ProcureRite — screen-wise integration map (BIP / OIC / ORDS + the OIC->table->ORDS flow)."""
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

TEAL = "FF2E4D4F"
HEADW = Font(bold=True, color="FFFFFFFF", size=11)
HEADFILL = PatternFill("solid", fgColor=TEAL)
WRAP = Alignment(vertical="top", wrap_text=True)
THIN = Border(*[Side(style="thin", color="FFD9DEE3")] * 4)
BOLD = Font(bold=True, color="FF26323C")
wb = Workbook()


def sheet(name, headers, rows, widths, heights=None):
    ws = wb.create_sheet(name)
    for c, h in enumerate(headers, 1):
        cell = ws.cell(1, c, h); cell.font = HEADW; cell.fill = HEADFILL; cell.alignment = WRAP
    for r, row in enumerate(rows, 2):
        for c, val in enumerate(row, 1):
            cell = ws.cell(r, c, val); cell.alignment = WRAP; cell.border = THIN
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = w
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = "A1:%s%d" % (get_column_letter(len(headers)), len(rows) + 1)
    ws.row_dimensions[1].height = 28
    return ws


# ---- Overview ----
ws = wb.active; ws.title = "Read me - patterns"
ws["A1"] = "ProcureRite — Integration Map (BIP / OIC / ORDS)"; ws["A1"].font = Font(bold=True, size=16, color=TEAL)
lines = [
    "",
    "Four things to know:",
    "  ORDS  = custom REST on the ProcureRite ATP database. The VBCS screens almost always call ORDS.",
    "  ATP tables = ProcureRite's own DB tables, named RITE_PDSC_*  (cache of Fusion data + ProcureRite's own data).",
    "  BIP   = Oracle BI Publisher reports (.xdo) that extract data FROM Oracle Fusion.",
    "  OIC   = Oracle Integration flows that RUN those BIP reports and load the result INTO the ATP tables (and do email/forecast).",
    "  Fusion REST = direct Oracle Fusion API, used for live writes (create requisition / PO / item / receipt, hold, send email).",
    "",
    "THE THREE DATA-FLOW PATTERNS (this is the key thing you asked about):",
    "",
    "  Pattern A — Cached master data (LOVs):",
    "     OIC integration runs a BIP report  ->  loads a RITE_PDSC_* table  ->  ORDS serves it to the screen.",
    "     Used for: projects, tasks, items, item categories, buyers, suppliers, currency, expenditure types,",
    "     inventory orgs, item on-hand. Some run on a SCHEDULE (Yes), some on demand (No).  =>  the screen reads ORDS (fast),",
    "     not Fusion live. (This is why data can be slightly stale until the job refreshes.)",
    "",
    "  Pattern B — Live write to Fusion:",
    "     VBCS  ->  Fusion REST directly. Used for create Requisition / PO / Negotiation / Item / Receipt, Hold/Release,",
    "     Send Email (via OIC). These are real-time transactions in Oracle.",
    "",
    "  Pattern C — On-demand ERP sync (the 'Refresh ERP' / 'Sync' buttons):",
    "     VBCS  ->  OIC (PDSC_REQ_PO_REC_DETAILS)  ->  runs BI reports for Req/PO/Receipt  ->  writes",
    "     RITE_PDSC_ORACLE_REQ_DETAILS / _PO_DETAILS / _REC_DETAILS  ->  ORDS view-only forms read those tables.",
    "     Used by: Oracle Requisition Details, Oracle Purchase Order Details, Procurement Execution (Refresh ERP).",
    "",
    "Tabs:  Screen -> BIP/OIC/ORDS   |   OIC/BIP jobs -> ATP tables   |   ORDS endpoint -> ATP table",
    "Source: ProcureRite_VBCS_OIC_BIP_ORDS_ATP_Details.xlsx + API Inventory + live screens.",
]
for i, t in enumerate(lines, 3):
    ws.cell(i, 1, t)
ws.column_dimensions["A"].width = 125

# ---- Screen-wise ----
screen_rows = [
    ["Project Procurement Plan",
     "PDSCProjectDetails, PDSCGetProjectByBU, PDSCGetTaskByProject, PDSCItemDetails, PDSCItemCategories, PDSCBuyerDetails, PDSCSupplierDetails, PDSCSupplierEmail, PDSCEXPTypes, PDSCGetInvOrgsByBU, PDSCGetUOMCodes, PDSCCurrencyCode, PDSCStrategyLov, PDSCLineTypes, PDSCItemOnHand, PDSCPlanDetails (GET+POST)",
     "A (BIP->ATP) for the LOVs: Projects(PDSC_POPULATE_PROJECTS->RITE_PDSC_PJF_PROJECTS_ALL), Tasks(PDSC_POPULATE_PROJ_TASKS->RITE_PDSC_PROJ_TASKS), Items(PDSC_POPULATE_EGP_ITEMS->RITE_PDSC_EGP_ITEMS), ItemCat(->RITE_PDSC_EGP_ITEM_CAT), Buyer(->RITE_PDSC_BUYER_DETAILS, scheduled), Suppliers(->RITE_PDSC_SUPPLIER_DETAILS), Currency(->RITE_PDSC_CURRENCY_CODE, sched), ExpType(->RITE_PDSC_EXP_TYPES, sched), InvOrg(->RITE_PDSC_INV_ORG, sched), ItemOnHand(->RITE_PDSC_ITEM_ONHAND, sched)",
     "Negotiation (RFQ): supplierNegotiations (when raised from here)",
     "PDSC_ITEMS_LOV_SYNC (item search)",
     "LOVs read from ORDS-cached ATP tables (loaded from Fusion by OIC+BIP jobs). The plan LINES are ProcureRite's own data: saved/read via ORDS PDSCPlanDetails (POST writes to the RITE plan table)."],

    ["Procurement Execution",
     "PDSCExecuteDetails, PDSCGetReqDetailsForExec/PODetails, PDSCPreparerRequesterDetails, PDSCOrclRestApi",
     "Reads the synced Req/PO tables (RITE_PDSC_ORACLE_REQ_DETAILS / _PO_DETAILS) populated by Pattern C",
     "Actions menu: Purchase Requisition (purchaseRequisitions), Purchase Order (draftPurchaseOrders + submit), Negotiation (supplierNegotiations)",
     "Refresh ERP Details -> PDSC_REQ_PO_REC_DETAILS (Pattern C); Initiate Supply Plan -> FORECAST_FBDI",
     "Create docs = live Fusion writes (B). 'Refresh ERP Details' = Pattern C: OIC runs BI reports, writes RITE_PDSC_ORACLE_* tables, then ORDS shows the updated status."],

    ["Cost Tracker",
     "PDSCCostTracker (+ Supplier/ItemNum/ItemCat LOVs), PDSCGetProjectByBU, PDSCGetOrgbyBU, PDSCProjectDetails, PDSCItemDetails, PDSCSupplierDetails, PDSCMaterialTrialAllocPO",
     "Reads ATP: plan data + synced PO/cost tables (RITE_PDSC_ORACLE_PO_DETAILS) + cached LOVs (Pattern A/C)",
     "—",
     "—",
     "Read-only dashboard. All from ORDS over ATP tables (planned data + Fusion PO/cost data previously synced by OIC+BIP)."],

    ["Delivery Tracker",
     "PDSCDeliveryTracker, PDSCDeliveryTrackerPO, PDSCGetProjectByBU, PDSCGetTaskByProject, PDSCProjectDetails, PDSCCostTrackerSupplierLOV, PDSCMaterialTrialAllocPO",
     "Reads ATP: synced PO schedule tables (RITE_PDSC_ORACLE_PO_DETAILS) + cached LOVs",
     "—",
     "—",
     "Read-only. ORDS over ATP; the PO dates come from Fusion via the OIC+BIP sync (Pattern C)."],

    ["Expedite Workbench",
     "PDSCExpediteWorkbench (GET+POST), PDSCCommunicationLog, PDSCPOAdditonalDetails, PDSCAssignee, PDSCGetProjectByBU, PDSCProjectDetails",
     "Reads cached LOVs (A) + the synced PO tables (C); expedite rows + comms + PO activities are ProcureRite data in ATP",
     "Hold / Release Hold: purchaseOrders/{id}/action/hold; Upload attachment: draftPurchaseOrders/{id}/child/attachments",
     "Send Email: SENDEMAILWITHATTACHMENT (OIC)",
     "Expedite data (PO Activities, Communication log) stored via ORDS in ATP. Hold/Release & attachments = live Fusion (B). Supplier email = OIC (B)."],

    ["Receiving (Material Trial Allocation)",
     "PDSCMaterialAlloc, PDSCGetItemsMaterialAlloc, PDSCMaterialTrialAllocPO, PDSCGetReceiptDetailsForExec (GET+POST), PDSCProjectDetails, PDSCItemDetails",
     "Reads ATP: synced PO + receipt tables (RITE_PDSC_ORACLE_PO_DETAILS / _REC_DETAILS, Pattern C) + cached items",
     "Create Receipt: receivingReceiptRequests (live) + GetReceiptErrors",
     "Receipt details sync via PDSC_REQ_PO_REC_DETAILS (Pattern C)",
     "Receipt is a live Fusion write (B); the receipt status then comes back through the OIC+BIP sync into RITE_PDSC_ORACLE_REC_DETAILS, read via ORDS."],

    ["Change History",
     "PDSCPlanDetailsAuditLog, PDSCPlanLineNumLOV, PDSCProjectDetails",
     "ProcureRite's own audit data in ATP (no Fusion source)",
     "—",
     "—",
     "Pure ORDS over ProcureRite's own audit table. No BIP/OIC/Fusion."],

    ["Supply Plan Exceptions",
     "Supply-plan exceptions dataset (PDSC ORDS read)",
     "Reads the supply-plan / exceptions ATP table",
     "—",
     "Generated by 'Initiate Supply Plan' -> FORECAST_FBDI (OIC) feeding planning",
     "OIC pushes demand into planning (Pattern B/C); the resulting exceptions land in an ATP table read via ORDS."],

    ["Oracle Requisition Details",
     "PDSCProjectDetails, PDSCProjectBasedReq, PDSCPRViewOnlyForm",
     "PDSCPRViewOnlyForm reads RITE_PDSC_ORACLE_REQ_DETAILS (Pattern C)",
     "—",
     "Sync -> PDSC_REQ_PO_REC_DETAILS: runs REPORT_REQUISITION_DETAILS.xdo -> writes RITE_PDSC_ORACLE_REQ_DETAILS",
     "CLEAR Pattern C example: click Sync -> OIC runs the BI requisition report -> saves into the RITE_PDSC_ORACLE_REQ_DETAILS table -> ORDS PDSCPRViewOnlyForm reads that table to show the requisition."],

    ["Oracle Purchase Order Details",
     "PDSCProjectDetails, PDSCMaterialTrialAllocPO, PDSCPOViewOnlyForm",
     "PDSCPOViewOnlyForm reads RITE_PDSC_ORACLE_PO_DETAILS (Pattern C / BIP PDSC_POPULATE_PO_DETAILS)",
     "—",
     "Sync -> PDSC_REQ_PO_REC_DETAILS: runs REPORT_PO_DETAILS.xdo -> writes RITE_PDSC_ORACLE_PO_DETAILS",
     "CLEAR Pattern C example: Sync -> OIC runs the BI PO report -> saves into RITE_PDSC_ORACLE_PO_DETAILS -> ORDS PDSCPOViewOnlyForm reads that table. ('No Data Found' = not synced yet.)"],

    ["Item Creation",
     "PDSCBUDetails, PDSCGetInvOrgsByBU, PDSCGetUOMCodes, PDSCCreateItem (POST, log)",
     "Cached LOVs (BU, inv org, UOM) via Pattern A",
     "Create Item: itemsV2 (POST, live in Oracle PIM)",
     "—",
     "Item is created LIVE in Fusion PIM (B); ProcureRite logs it via ORDS. The new item later appears in plans once the item BIP job refreshes RITE_PDSC_EGP_ITEMS."],

    ["Admin (Application Maintenance)",
     "PDSCBUDetails, PDSCAppMaintenance (GET reads rite_pdsc_application_maintenance; POST saves it)",
     "Config stored in ProcureRite's own ATP table (rite_pdsc_application_maintenance)",
     "—",
     "—",
     "Pure ORDS: settings read/written to the ProcureRite ATP config table. No BIP/OIC/Fusion."],
]
sheet("Screen - BIP-OIC-ORDS",
      ["Screen", "ORDS endpoints the screen calls", "Behind ORDS: master data via BIP+OIC -> ATP table (Pattern A/C)",
       "Direct Oracle Fusion REST (live - Pattern B)", "OIC flows (on-demand sync / email / forecast)", "How the data flows (plain)"],
      screen_rows, [26, 40, 52, 34, 40, 56])

# ---- OIC/BIP jobs -> ATP tables ----
job_rows = [
    ["PDSC_REQ_PO_REC_DETAILS", "No (on demand - 'Refresh ERP'/'Sync')", "REPORT_REQUISITION_DETAILS / RECEIPT / NEG_REQ / NEG_PO / PO / PREP_REQUESTER_DETAILS .xdo", "RITE_PDSC_ORACLE_REQ_DETAILS, RITE_PDSC_ORACLE_PO_DETAILS, RITE_PDSC_ORACLE_REC_DETAILS, RITE_PDSC_PREP_REQ_DETAILS", "Procurement Execution, Oracle Requisition, Oracle PO, Receiving (Pattern C)"],
    ["PDSC_POPULATE_PROJECTS", "No", "REPORT_PROJECTS_ALL.xdo", "RITE_PDSC_PJF_PROJECTS_ALL", "Plan, Execution, Cost, Delivery, Receiving (project LOV)"],
    ["PDSC_POPULATE_PROJ_TASKS / PDSC_POPULATE_TASKS", "No", "REPORT_TASKS_DETAILS / REPORTS_PRJ_TASKS_ALL.xdo", "RITE_PDSC_PROJ_TASKS, RITE_PDSC_TASK_DETAILS", "Plan, Execution, Delivery, Expedite (task LOV)"],
    ["PDSC_POPULATE_PROJ_DETAILS", "No", "REPORT_PROJECT_DETAILS.xdo", "RITE_PDSC_PROJECT_DETAILS", "Plan header (PDSCGetProjectByBU)"],
    ["PDSC_POPULATE_EGP_ITEMS / PDSC_POPULATE_ALL_TABLES", "No", "REPORT_EGP_ITEMS_ALL.xdo", "RITE_PDSC_EGP_ITEMS", "Plan, Receiving (item LOV)"],
    ["PDSC_POPULATE_EGP_ITEM_CAT", "No", "REPORT_EGP_ITEM_CAT_ALL.xdo", "RITE_PDSC_EGP_ITEM_CAT", "Plan, Cost (item category LOV)"],
    ["PDSC_POPULATE_BUYER", "Yes (scheduled)", "REPORT_BUYER_INFORMATION.xdo  (Fusion: buyersLOV)", "RITE_PDSC_BUYER_DETAILS", "Plan (buyer LOV)"],
    ["PDSC_POPULATE_CURRENCY_CODE", "Yes (scheduled)", "REPORT_CURRENCY_CODE_INFORMATION.xdo  (Fusion: preferredCurrenciesLOV)", "RITE_PDSC_CURRENCY_CODE", "Plan (currency LOV)"],
    ["PDSC_POPULATE_EXPENDITURE_TYPE", "Yes (scheduled)", "REPORT_EXPENDITURE_TYPE_REPORT.xdo", "RITE_PDSC_EXP_TYPES", "Plan (expenditure type LOV)"],
    ["PDSC_POPULATE_INV_ORG", "Yes (scheduled)", "REPORT_INV_ORG_INFORMATION.xdo", "RITE_PDSC_INV_ORG", "Plan, Item Creation (inventory org LOV)"],
    ["PDSC_POPULATE_INV_SUB_INVENTORY", "Yes (scheduled)", "INV_SUB_INVENTORY_REPORT.xdo", "RITE_PDSC_INV_SUBINVENTORIES", "Receiving / inventory"],
    ["PDSC_ITEM_ONHAND", "Yes (scheduled)", "REPORT_ITEM_ONHAND.xdo", "RITE_PDSC_ITEM_ONHAND", "Plan, Execution (Item On Hand)"],
    ["PDSC_POPULATE_SUPPLIERS", "No", "REPORT_SUPPLIER_DETAILS.xdo  (Fusion: suppliers)", "RITE_PDSC_SUPPLIER_DETAILS", "Plan, Cost (supplier LOV)"],
    ["PDSC_POPULATE_APPR_SUPPLIERS / Approved_Suppliers", "No / Yes", "REPORT_APPROVED_SUPPLIERS / Approved_Suppliers_Rpt.xdo", "RITE_PDSC_APPROVED_SUPPLIER(S)", "Negotiation / approved-supplier lists"],
    ["PDSC_POPULATE_HR_ORG", "Yes (scheduled)", "REPORT_HR_ORG_REPORT.xdo", "RITE_PDSC_HR_ORG_DETAILS", "org / assignee context"],
    ["PDSC_POPULATE_PO_DETAILS", "No", "REPORT_PO_DETAILS.xdo  (Fusion: draftPurchaseOrders)", "RITE_PDSC_ORACLE_PO_DETAILS", "Oracle PO Details, Delivery, Cost"],
]
sheet("OIC-BIP jobs - ATP tables",
      ["OIC integration", "Scheduled?", "BI Publisher report (.xdo)  [+ Fusion source]", "ATP table(s) it loads (RITE_PDSC_*)", "Used by screen(s)"],
      job_rows, [40, 30, 52, 46, 40])

# ---- ORDS endpoint -> ATP table (key view-only/config) ----
ords_tbl = [
    ["PDSCAppMaintenance", "GET / POST", "rite_pdsc_application_maintenance", "Admin settings (read & save)"],
    ["PDSCPRViewOnlyForm", "GET", "RITE_PDSC_ORACLE_REQ_DETAILS", "Reads requisition synced by OIC (Pattern C)"],
    ["PDSCPOViewOnlyForm", "GET", "RITE_PDSC_ORACLE_PO_DETAILS", "Reads PO synced by OIC (Pattern C)"],
    ["PDSCGetReceiptDetailsForExec", "GET / POST", "RITE_PDSC_ORACLE_REC_DETAILS", "Reads receipt synced by OIC (Pattern C)"],
    ["PDSCPlanDetails", "GET / POST", "ProcureRite plan-lines table", "The project plan (ProcureRite-owned data)"],
    ["PDSCPlanDetailsAuditLog", "GET", "ProcureRite audit table", "Change History"],
    ["PDSCExpediteWorkbench", "GET / POST", "ProcureRite expedite table", "Expedite Workbench rows"],
    ["PDSCBuyerDetails / PDSCSupplierDetails / PDSCItemDetails / ...", "GET", "RITE_PDSC_BUYER_DETAILS / _SUPPLIER_DETAILS / _EGP_ITEMS / ...", "Cached Fusion master data (Pattern A)"],
]
sheet("ORDS endpoint - ATP table",
      ["ORDS endpoint (PDSC...)", "Handler", "ATP table it reads/writes", "Note"],
      ords_tbl, [44, 14, 46, 50])

# ---- Full REST endpoints (read straight from the source doc) ----
SRC = r"C:/Users/SaicharanVadlakonda/Downloads/PAAS-ProcureRite/PAAS-ProcureRite/Technical Documentation/ProcureRite_VBCS_OIC_BIP_ORDS_ATP_Details.xlsx"
try:
    import openpyxl as _ox
    sws = _ox.load_workbook(SRC, read_only=True, data_only=True)["VBCS-FieldName-API"]

    def _layer(u):
        if "ords/pdsc" in u:
            return "ORDS"
        if "fscmRestApi" in u:
            return "Fusion REST"
        if "integration" in u and "oraclecloud" in u:
            return "OIC"
        return ""

    ep_rows = []; cur = ""
    for row in sws.iter_rows(min_row=2, values_only=True):
        vals = [("" if v is None else str(v)).strip() for v in (list(row) + [""] * 7)[:7]]
        _sno, screen, field, ords, _qp, _pl, fus = vals
        if screen:
            cur = screen
        main = " ".join(ords.split())
        fsrc = " ".join(fus.split())
        if not (field or main or fsrc):
            continue
        ep_rows.append([cur, field or "(see action above)", _layer(main), main, fsrc])
    sheet("Full REST endpoints",
          ["Screen", "Field / Action", "Layer", "Endpoint URL (actual call)", "Underlying Fusion REST (BIP source / direct)"],
          ep_rows, [26, 40, 14, 70, 70])
except Exception as e:  # noqa
    print("WARN: could not read source for full endpoints:", e)

out = r"C:/Users/SaicharanVadlakonda/Downloads/ProcureRite_Integration_Map_v2.xlsx"
wb.save(out)
print("SAVED:", out, "sheets:", wb.sheetnames)
