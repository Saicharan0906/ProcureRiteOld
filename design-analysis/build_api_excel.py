# -*- coding: utf-8 -*-
"""ProcureRite API call inventory -> Excel (ORDS / OIC / Fusion REST + screen map)."""
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

TEAL = "FF2E4D4F"; HEADW = Font(bold=True, color="FFFFFFFF", size=11)
HEADFILL = PatternFill("solid", fgColor=TEAL)
WRAP = Alignment(vertical="top", wrap_text=True)
THIN = Border(*[Side(style="thin", color="FFD9DEE3")] * 4)

wb = Workbook()


def sheet(name, headers, rows, widths):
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
    ws.row_dimensions[1].height = 26
    return ws


# ---- Sheet 0: Overview ----
ws = wb.active; ws.title = "Overview"
ws["A1"] = "ProcureRite — REST API Call Inventory"; ws["A1"].font = Font(bold=True, size=16, color=TEAL)
notes = [
    "",
    "Three integration styles:",
    "  • ORDS  — custom REST on the ProcureRite ATP database (service PDSCBUDetails). Holds ProcureRite data (plan, cost,",
    "            delivery, expedite, audit) AND caches Fusion master data / LOVs. Fast; BIP-synced so can be slightly stale.",
    "  • FUSION — direct Oracle Fusion SaaS REST (fscmRestApi, mostly via the 'dev20' connection). Used for WRITES",
    "            (create Requisition / PO / Negotiation / Receipt / Item) and accuracy-critical reads.",
    "  • OIC    — Oracle Integration Cloud middleware: Refresh ERP (sync Req/PO/Receipt status), supplier email,",
    "            item-LOV sync, Forecast FBDI.",
    "",
    "Rule of thumb:  lists/LOVs -> ORDS   |   create/submit documents -> Fusion   |   Refresh/Sync & email -> OIC.",
    "",
    "Backends (services/catalog.json):",
    "  PDSC (ORDS)   : http://129.158.228.138:8080/ords/pdsc/PDSC   (anonymous)",
    "  fscmRestApi   : <fusion-tenant>/fscmRestApi/resources/11.13.18.05",
    "  OIC           : https://riteoicdev-...integration.us-ashburn-1.ocp.oraclecloud.com/ic/api/integration/...",
    "",
    "Tabs:  ORDS APIs  |  OIC APIs  |  Fusion REST APIs  |  Screen -> APIs",
    "Source: ProcureRite_API_Inventory + services/ + live screens.",
]
for i, line in enumerate(notes, 3):
    ws.cell(i, 1, line)
ws.column_dimensions["A"].width = 120

# ---- Sheet 1: ORDS ----
ords_rows = [
    ["getPDSCBUDetails", "GET", "Read/LOV", "Business Units list", "Plan, Cost Tracker"],
    ["getPDSCProjectDetails", "GET", "Read/LOV", "Projects list / project header", "Plan, Execution, Cost, Delivery, Receiving, Req/PO views"],
    ["getPDSCGetProjectByBU", "GET", "Read/LOV", "Project header by BU/number/name (BU, org, dates, status, project_id)", "Plan, Execution, Cost, Delivery, Expedite"],
    ["getPDSCGetOrgbyBU", "GET", "Read/LOV", "Project organizations for a BU", "Plan, Cost Tracker"],
    ["getPDSCGetTaskByProject", "GET", "Read/LOV", "WBS tasks for a project", "Plan, Execution, Delivery, Expedite"],
    ["getPDSCItemDetails", "GET", "Read/LOV", "Items (number, desc, UOM, on-hand)", "Plan, Cost Tracker"],
    ["getPDSCItemCategories", "GET", "Read/LOV", "Item catalog categories", "Plan"],
    ["getPDSCBuyerDetails", "GET", "Read/LOV", "Buyers / procurement agents for a BU", "Plan"],
    ["getPDSCSupplierDetails", "GET", "Read/LOV", "Suppliers", "Plan, Cost Tracker"],
    ["getPDSCSupplierEmail", "GET", "Read/LOV", "Supplier email addresses", "Plan, Expedite"],
    ["getPDSCSupplierSiteDetails", "GET", "Read/LOV", "Supplier sites", "Execution / Negotiation"],
    ["getPDSCEXPTypes", "GET", "Read/LOV", "Expenditure types (PPM costing)", "Plan, Admin"],
    ["getPDSCLineTypes", "GET", "Read/LOV", "Purchasing line types (Goods/Services)", "Plan, Admin"],
    ["getPDSCStatusLOV", "GET", "Read/LOV", "Plan-line status values", "Plan"],
    ["getPDSCStrategyLov", "GET", "Read/LOV", "Acquisition strategy objectives", "Plan"],
    ["getPDSCGetInvOrgsByBU", "GET", "Read/LOV", "Inventory orgs for a BU", "Plan"],
    ["getPDSCGetUOMCodes", "GET", "Read/LOV", "Units of measure", "Plan"],
    ["getPDSCCurrencyCode", "GET", "Read/LOV", "Currency codes", "Plan"],
    ["getPDSCDestinationType", "GET", "Read/LOV", "Destination type (Inventory/Expense)", "Plan"],
    ["getPDSCPlanLineNumLOV", "GET", "Read/LOV", "Plan line numbers for a project", "Change History, Execution"],
    ["getPDSCProjectTempaltesLOV", "GET", "Read/LOV", "Project templates (execution project)", "Admin"],
    ["getPDSCPreparerRequesterDetails", "GET", "Read/LOV", "Preparer / requester persons", "Execution"],
    ["getPDSCAssignee", "GET", "Read/LOV", "PO activities assignees", "Expedite"],
    ["getPDSCItemOnHand", "GET", "Read", "Live on-hand quantity for an item", "Plan, Execution"],
    ["getPDSC_PAGE_RESTRICTION", "GET", "Read", "Page/role access restrictions", "All (security)"],
    ["getPDSCAppMaintenance", "GET", "Read", "Admin settings per BU (drives conditional UI)", "Admin, Plan, Execution, Expedite, Receiving, PO/Req views"],
    ["getPDSCPlanDetails", "GET", "Dataset", "Plan lines for a project (the grid data)", "Project Procurement Plan"],
    ["getPDSCPlanDetailsAuditLog", "GET", "Dataset", "Audit trail of plan-line changes", "Change History"],
    ["getPDSCCostTracker", "GET", "Dataset", "Planned vs actual cost rows", "Cost Tracker"],
    ["getPDSCCostTrackerSupplierLOV / ItemNumLOV / ItemCatLOV", "GET", "LOV", "Cost-tracker filter LOVs", "Cost Tracker, Delivery"],
    ["getPDSCDeliveryTracker / getPDSCDeliveryTrackerPO", "GET", "Dataset", "Delivery schedule rows (PO + schedules)", "Delivery Tracker"],
    ["getPDSCExpenAnalyze", "GET", "Dataset", "Expedite analysis dataset", "Expedite Analysis"],
    ["getPDSCExpediteWorkbench", "GET", "Dataset", "PO schedules / expedite rows", "Expedite Workbench"],
    ["getPDSCExpediteDocuments", "GET", "Dataset", "Documents attached to a PO line", "Expedite Workbench"],
    ["getPDSCCommunicationLog", "GET", "Dataset", "Supplier communication log", "Expedite Workbench"],
    ["getPDSCPOAdditonalDetails", "GET", "Dataset", "Additional PO details", "Expedite Workbench"],
    ["getPDSCMaterialAlloc / getPDSCGetItemsMaterialAlloc / getPDSCMaterialTrialAllocPO", "GET", "Dataset", "Material allocation / receiving rows", "Receiving, Cost, Delivery"],
    ["getPDSCGetReceiptDetailsForExec", "GET", "Dataset", "Receipt details for execution", "Receiving"],
    ["getPDSCExecuteDetails", "GET", "Dataset", "Execution plan lines", "Procurement Execution"],
    ["getPDSCGetReqDetailsForExec2 / getPDSCGetPODetailsForExec", "GET", "Dataset", "Req / PO details for execution", "Procurement Execution"],
    ["getPDSCProjectBasedReq", "GET", "Dataset", "Project-based requisitions", "Execution / Req view"],
    ["getPDSCPRViewOnlyForm", "GET", "Dataset", "Requisition view-only form data", "Oracle Requisition Details"],
    ["getPDSCPOViewOnlyForm / getOraclePoDetails", "GET", "Dataset", "PO view-only form data", "Oracle Purchase Order Details"],
    ["getPDSCNegotiationStyle / Type / Template", "GET", "LOV", "Negotiation (RFQ) style/type/template LOVs", "Execution / Negotiation"],
    ["getPDSCHROrgDetails", "GET", "Read/LOV", "HR organization details", "Item Creation / Admin"],
    ["postPDSCPlanDetails", "POST", "WRITE", "Create / update a plan line; mark Ready for Procurement", "Project Procurement Plan"],
    ["deletePDSCPlanDetails", "DELETE", "WRITE", "Delete a plan line (uri plan_id)", "Project Procurement Plan"],
    ["postPDSCExecuteDetails", "POST", "WRITE", "Save execution details", "Procurement Execution"],
    ["postPDSCGetReqDetailsForExec / ...PODetails... / ...ReceiptDetails...", "POST", "WRITE", "Persist req/PO/receipt selections for execution", "Execution, Receiving"],
    ["postPDSCPopulateNegotiation", "POST", "WRITE", "Populate negotiation (RFQ) lines", "Execution / Negotiation"],
    ["postPDSCDeliveryTracker", "POST", "WRITE", "Save delivery tracker data", "Delivery Tracker"],
    ["postPDSCExpediteWorkbench / postPDSCCommunicationLog / postPDSCPOAdditonalDetails", "POST", "WRITE", "Save expedite rows / comms / PO details", "Expedite Workbench"],
    ["postPDSCAppMaintenance", "POST", "WRITE", "Save Admin settings", "Admin"],
    ["postPDSCCreateItem", "POST", "WRITE", "Log/link created item", "Item Creation"],
    ["postPDSCOrclRestApi", "POST", "WRITE", "Error/debug logger (writes trace id)", "All (Enable Trace)"],
]
sheet("ORDS APIs", ["Operation (PDSCBUDetails)", "HTTP", "Type", "Purpose", "Called by screen(s)"],
      ords_rows, [46, 8, 11, 50, 42])

# ---- Sheet 2: OIC ----
oic_rows = [
    ["RefreshERP", "PopulateReqPoRecDetails", "POST", "PDSC_REQ_PO_REC_DETAIL/1.0", "Refresh ERP Details — sync Req/PO/Receipt status from Fusion", "Procurement Execution, Oracle Requisition, Oracle Purchase Order"],
    ["SyncData", "postPopulateReqPoRecDetails", "POST", "PDSC_REQ_PO_REC_DETAIL/1.0 (v2)", "ERP data sync (v2)", "ERP sync"],
    ["PDSC_OIC", "getPDSC_PAAS_EXT...ITEMS_LOV_SYNC1_0", "GET", "PDSC_ITEMS_LOV_SYNC/1.0", "Item LOV sync (item search across 500+ items)", "Project Procurement Plan, Procurement Execution"],
    ["PDSC_OIC", "sendmail (MAIL_NOTIFICATION)", "POST", "MAIL_NOTIFICATION/1.0/sendmail", "Send supplier email from Expedite", "Expedite Workbench"],
    ["PDSC_OIC", "Forecast (FORECAST_FBDI)", "POST", "FORECAST_FBDI_INT/1.0/Forecast", "Forecast / FBDI load", "Procurement Execution"],
    ["emailNotification", "postNotify", "POST", "SENDEMAIL/1.0 /notify", "Email notification", "Notifications"],
    ["mailNotification", "postNotify", "POST", "SENDEMAIL / SENDEMAILWITHATTACHMENT", "Email with attachment", "Notifications"],
]
sheet("OIC APIs", ["Service connection", "Operation", "HTTP", "OIC flow", "Purpose", "Called by screen(s)"],
      oic_rows, [20, 34, 8, 34, 46, 40])

# ---- Sheet 3: Fusion REST ----
fus_rows = [
    ["dev20", "getProjects", "GET", "/projects (q LIKE, expand=Tasks)", "Project type-ahead search + tasks", "Plan, Req view"],
    ["dev20", "getProcurementAgents-Buyer", "GET", "/procurementAgents", "Buyers LOV", "Plan"],
    ["dev20", "getCurrenciesLOV", "GET", "/currenciesLOV", "Currency LOV", "Plan, Req view"],
    ["dev20", "getLineTypes", "GET", "/purchasingLineTypes", "Line type LOV", "Plan, Admin"],
    ["dev20", "getExpenditureTypesLOV", "GET", "/expenditureTypes", "Expenditure type LOV", "Plan"],
    ["dev20", "getInventoryOrganizationsLOV", "GET", "/inventoryOrganizations", "Inventory org LOV", "Plan"],
    ["dev20", "getUnitsOfMeasure", "GET", "/unitsOfMeasure", "UOM LOV", "Item Creation"],
    ["dev20", "getGenericLookups / _YesORNo", "GET", "/genericLookups", "Generic lookups (Yes/No etc.)", "Plan, Admin"],
    ["dev20", "getPriceBreakType / getProjectTemplatesLOV2 / getBuyerId", "GET", "various", "Misc LOVs", "Admin, Receiving"],
    ["dev20 / ItemCreation", "postItemsV2", "POST", "/itemsV2", "Create item in Fusion PIM", "Item Creation"],
    ["createProject", "postProjects", "POST", "/projects", "Create project", "(project creation)"],
    ["dev20 / POST_PurchaseRequisitions", "postPurchaseRequisitions", "POST", "/purchaseRequisitions", "Create requisition", "Procurement Execution"],
    ["POST_Submit_PurchaseRequisitions", "submitRequisition", "POST", "/purchaseRequisitions/{id}/action/submitRequisition", "Submit requisition", "Procurement Execution"],
    ["dev20 / POST_requisitionProcessingRequests", "postRequisitionProcessingRequests (+ processRequest)", "POST", "/requisitionProcessingRequests", "Process requisition into PO", "Procurement Execution"],
    ["dev20", "AddLinesToRFQ", "POST", "/supplierNegotiations/.../lines", "Add lines to an RFQ", "Procurement Execution"],
    ["POST_DraftPurchaseOrder", "postDraftPurchaseOrders (+ attachments)", "POST", "/draftPurchaseOrders", "Create draft PO", "Execution, Expedite"],
    ["Submit_PO", "submit", "POST", "/draftPurchaseOrders/{id}/action/submit", "Submit PO", "Procurement Execution"],
    ["POST_SupplierNegotiations", "postSupplierNegotiations (+ CreateFromTemplate, lines, PATCH)", "POST/PATCH", "/supplierNegotiations", "Create / update RFQ negotiation", "Plan, Execution / Negotiation"],
    ["Create_Receipt", "postReceivingReceiptRequests (+ ReciptErrors)", "POST", "/receivingReceiptRequests", "Create receipt", "Receiving"],
    ["PoOnHold / removePOHold (dev20 HOLD-PO/removeHold)", "hold / removeHold", "POST", "/purchaseOrders/{id}/action/hold | removeHold", "Hold / release PO line", "Expedite Workbench"],
    ["ucmFileUpload", "postErpintegrations", "POST", "/erpintegrations", "UCM file upload (attachments/import)", "Import / attachments"],
]
sheet("Fusion REST APIs", ["Service connection", "Operation", "HTTP", "Fusion resource", "Purpose", "Called by screen(s)"],
      fus_rows, [30, 44, 10, 42, 40, 34])

# ---- Sheet 4: Screen -> APIs ----
scr_rows = [
    ["Project Procurement Plan", "getPDSCPlanDetails, postPDSCPlanDetails, getPDSCGetProjectByBU, getPDSCGetTaskByProject, getPDSCItemDetails, getPDSCItemCategories, getPDSCBuyerDetails, getPDSCSupplier*, getPDSCEXPTypes, getPDSCGetInvOrgsByBU, getPDSCGetUOMCodes, getPDSCItemOnHand", "getProjects, getProcurementAgents-Buyer, getCurrenciesLOV, getLineTypes, getExpenditureTypesLOV, getInventoryOrganizationsLOV; POST_SupplierNegotiations", "PDSC_ITEMS_LOV_SYNC"],
    ["Procurement Execution", "getPDSCExecuteDetails, getPDSCGetReqDetailsForExec/PODetails, getPDSCPreparerRequesterDetails, postPDSCOrclRestApi", "postPurchaseRequisitions, postRequisitionProcessingRequests(+ProcessRequest), AddLinesToRFQ, POST_DraftPurchaseOrder, Submit_PO, POST_SupplierNegotiations", "RefreshERP, FORECAST_FBDI"],
    ["Cost Tracker", "getPDSCCostTracker (+Supplier/ItemNum/ItemCat LOVs), getPDSCGetProjectByBU, getPDSCGetOrgbyBU, getPDSCProjectDetails, getPDSCItemDetails, getPDSCSupplierDetails, getPDSCMaterialTrialAllocPO", "—", "—"],
    ["Delivery Tracker", "getPDSCDeliveryTracker(+PO), getPDSCGetProjectByBU, getPDSCGetTaskByProject, getPDSCProjectDetails, getPDSCCostTrackerSupplierLOV, getPDSCMaterialTrialAllocPO", "—", "—"],
    ["Expedite Workbench", "getPDSCExpediteWorkbench(+post), getPDSCExpediteDocuments, getPDSCCommunicationLog(+post), getPDSCPOAdditonalDetails(+post), getPDSCGetProjectByBU, getPDSCGetTaskByProject", "HOLD-PO/removeHold, PoOnHold/removePOHold, POST_DraftPurchaseOrder (attachments)", "MAIL_NOTIFICATION (sendmail)"],
    ["Receiving (Material Trial Alloc.)", "getPDSCMaterialAlloc, getPDSCGetItemsMaterialAlloc, getPDSCMaterialTrialAllocPO, getPDSCGetReceiptDetailsForExec(+post), getPDSCGetProjectByBU", "Create_Receipt (postReceivingReceiptRequests, ReciptErrors), getBuyerId", "—"],
    ["Change History", "getPDSCPlanDetailsAuditLog, getPDSCPlanLineNumLOV", "—", "—"],
    ["Supply Plan Exceptions", "supply-plan-exceptions dataset (PDSC) — confirm op id", "—", "—"],
    ["Oracle Requisition Details", "getPDSCPRViewOnlyForm, getPDSCProjectDetails", "getCurrenciesLOV, getProjects", "RefreshERP (Sync)"],
    ["Oracle Purchase Order Details", "getPDSCPOViewOnlyForm, getPDSCMaterialTrialAllocPO, getPDSCProjectDetails", "—", "RefreshERP (Sync)"],
    ["Item Creation", "postPDSCCreateItem, postPDSCOrclRestApi", "postItemsV2, getUnitsOfMeasure", "—"],
    ["Admin (App Maintenance)", "getPDSCAppMaintenance, postPDSCAppMaintenance, postPDSCOrclRestApi", "getLineTypes, getGenericLookups, getPriceBreakType, getProjectTemplatesLOV2", "—"],
]
sheet("Screen - APIs", ["Screen", "ORDS (PDSCBUDetails)", "Fusion REST (dev20 / fscmRestApi)", "OIC"],
      scr_rows, [30, 70, 60, 26])

wb.remove(wb["Sheet"]) if "Sheet" in wb.sheetnames else None
out = r"C:/Users/SaicharanVadlakonda/Downloads/ProcureRite_API_Calls.xlsx"
wb.save(out)
print("SAVED:", out, "sheets:", wb.sheetnames)
