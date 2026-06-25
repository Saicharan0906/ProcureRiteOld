# -*- coding: utf-8 -*-
"""ProcureRite demo deck: screenshot + field-by-field SaaS explanation + APIs per screen."""
import os
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import MSO_ANCHOR

TEAL = RGBColor(0x2E, 0x4D, 0x4F)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
DARK = RGBColor(0x26, 0x32, 0x3C)
ORDS = RGBColor(0x1A, 0x4F, 0x8A)
FUS = RGBColor(0x15, 0x68, 0x3A)
OIC = RGBColor(0x9A, 0x52, 0x00)
BORDER = RGBColor(0xCF, 0xD6, 0xDC)

SHOTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "shots")
prs = Presentation()
prs.slide_width = Inches(13.333); prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]
SW, SH = prs.slide_width, prs.slide_height


def _tagcol(line):
    for k, c in (("ORDS:", ORDS), ("FUSION:", FUS), ("OIC:", OIC)):
        if line.upper().startswith(k):
            return c, len(k)
    return None, 0


def _titlebar(s, title):
    bar = s.shapes.add_shape(1, 0, 0, SW, Inches(0.82))
    bar.fill.solid(); bar.fill.fore_color.rgb = TEAL; bar.line.fill.background()
    tt = s.shapes.add_textbox(Inches(0.45), Inches(0.08), Inches(12.4), Inches(0.66)).text_frame
    tt.vertical_anchor = MSO_ANCHOR.MIDDLE
    r = tt.paragraphs[0].add_run(); r.text = title
    r.font.size = Pt(24); r.font.bold = True; r.font.color.rgb = WHITE


def _bodybox(s, top_in, blocks, body_pt=11.5):
    box = s.shapes.add_textbox(Inches(0.5), Inches(top_in), Inches(12.35), Inches(7.25 - top_in)).text_frame
    box.word_wrap = True
    first = True
    for heading, bullets in blocks:
        hp = box.paragraphs[0] if first else box.add_paragraph(); first = False
        hr = hp.add_run(); hr.text = heading
        hr.font.size = Pt(13); hr.font.bold = True; hr.font.color.rgb = TEAL
        hp.space_before = Pt(4); hp.space_after = Pt(1)
        for b in bullets:
            bp = box.add_paragraph(); bp.level = 1
            col, off = _tagcol(b)
            if col:
                r1 = bp.add_run(); r1.text = b[:off]; r1.font.bold = True; r1.font.color.rgb = col; r1.font.size = Pt(body_pt)
                r2 = bp.add_run(); r2.text = b[off:]; r2.font.size = Pt(body_pt); r2.font.color.rgb = DARK
            else:
                r = bp.add_run(); r.text = "• " + b; r.font.size = Pt(body_pt); r.font.color.rgb = DARK


def title_slide(title, subtitle, foot):
    s = prs.slides.add_slide(BLANK)
    bg = s.shapes.add_shape(1, 0, 0, SW, SH); bg.fill.solid(); bg.fill.fore_color.rgb = TEAL; bg.line.fill.background()
    tb = s.shapes.add_textbox(Inches(0.8), Inches(2.2), Inches(11.7), Inches(2.4)).text_frame; tb.word_wrap = True
    r = tb.paragraphs[0].add_run(); r.text = title; r.font.size = Pt(42); r.font.bold = True; r.font.color.rgb = WHITE
    p2 = tb.add_paragraph(); r2 = p2.add_run(); r2.text = subtitle; r2.font.size = Pt(19); r2.font.color.rgb = RGBColor(0xD7, 0xE3, 0xE5)
    fb = s.shapes.add_textbox(Inches(0.8), Inches(6.7), Inches(11.7), Inches(0.5)).text_frame
    fr = fb.paragraphs[0].add_run(); fr.text = foot; fr.font.size = Pt(12); fr.font.color.rgb = RGBColor(0xB8, 0xC8, 0xCA)


def text_slide(title, blocks, body_pt=14):
    s = prs.slides.add_slide(BLANK); _titlebar(s, title); _bodybox(s, 1.05, blocks, body_pt)


def screen_slide(title, image, blocks, body_pt=11):
    s = prs.slides.add_slide(BLANK); _titlebar(s, title)
    top = 1.0
    path = os.path.join(SHOTS, image)
    if os.path.exists(path):
        pic = s.shapes.add_picture(path, Inches(0.42), Inches(top), width=Inches(12.5))
        maxh = Inches(2.95)
        if pic.height > maxh:
            f = maxh / pic.height; pic.width = int(pic.width * f); pic.height = int(maxh)
        pic.left = int((SW - pic.width) / 2)
        try:
            pic.line.color.rgb = BORDER; pic.line.width = Pt(0.75)
        except Exception:
            pass
        top = (pic.top + pic.height) / 914400.0 + 0.12
    else:
        ph = s.shapes.add_shape(1, Inches(0.42), Inches(top), Inches(12.5), Inches(2.0))
        ph.fill.solid(); ph.fill.fore_color.rgb = RGBColor(0xEC, 0xEF, 0xF1); ph.line.color.rgb = BORDER
        ph.text_frame.paragraphs[0].add_run().text = "[ screenshot: %s ]" % image
        top = 3.2
    _bodybox(s, top, blocks, body_pt)


# ================= CONTENT =================
title_slide("ProcureRite — Screen & Field Guide",
            "Project-centric procurement planning & execution on Oracle VBCS (Redwood), integrated with Oracle Fusion via ORDS, OIC and direct REST. Each screen: what every field means in SaaS + the exact APIs.",
            "Demo understanding deck  •  grounded in ProcureRite API Inventory / Scenarios / FDD + live screens + team walkthrough")

text_slide("1. What is ProcureRite & how it integrates", [
    ("Purpose", [
        "Plan, track & execute material procurement aligned to a project's WBS; material-level cost & delivery visibility.",
        "Built on Oracle VBCS (Redwood); integrates with Oracle Fusion ERP (PPM, Procurement, Inventory, PIM).",
    ]),
    ("Three integration styles (say this when asked 'ORDS or OIC?')", [
        "ORDS: custom REST on the ProcureRite ATP DB — holds ProcureRite data (plan, cost, delivery, expedite, audit) + caches Fusion LOVs. Fast; BIP-synced so can be slightly stale.",
        "FUSION: direct Oracle Fusion REST (fscmRestApi) — used for WRITES (create Requisition / PO / Negotiation / Receipt / Item) and accuracy-critical reads.",
        "OIC: Oracle Integration — Refresh ERP (sync Req/PO/Receipt status), email to suppliers, item-LOV sync, Forecast FBDI.",
        "Rule of thumb: lists/LOVs -> ORDS  |  create/submit documents -> Fusion  |  Refresh/Sync & email -> OIC.",
    ]),
    ("Lifecycle (screen order)", [
        "Plan -> Procurement Execution -> Expedite Workbench -> Receiving -> Delivery Tracker -> Cost Tracker (+ Req/PO views, Change History, Supply Exceptions, Item Creation, Admin).",
    ]),
])

screen_slide("2. Project Procurement Plan — search & header fields", "01_project_procurement_plan.png", [
    ("Purpose", ["The foundation: PM builds the material plan against project WBS tasks. Status flows Draft -> Ready for Procurement."]),
    ("Each field & its meaning in SaaS", [
        "Project Number — the Fusion PPM project; 500+ projects so it's type-ahead. Selecting it loads the plan and auto-fills the header.",
        "Project Name — the project's descriptive name (auto-filled, read-only).",
        "Business Unit — Fusion BU owning the project; controls which orgs / buyers / suppliers are valid.",
        "Project Organization — the carrying/owning organization (PPM); scopes inventory orgs.",
        "Item Category — Fusion catalog category; filters/classifies the item.",
        "Buyer — Fusion procurement agent responsible for the line.",
        "Start / Finish Date, Status, Project Manager — project header context pulled from Fusion (read-only).",
        "Enable Trace / Trace ID — turns on backend call tracing (logs a trace id via OIC) for debugging.",
    ]),
])
text_slide("2b. Project Procurement Plan — line fields, actions & APIs", [
    ("Plan-line columns (each line = one material requirement)", [
        "Task Number / Name — the WBS task the material is for; sets planned start/finish dates.",
        "Critical — flags a line for expediting priority.   Line Number — unique id within the project.   Line Type — Goods / Services.",
        "Item On Hand — live on-hand qty link (drills to inventory); shows only if Admin 'Show Item On Hand' is on.",
        "Item Number / Description, Tag Number, Item Category — the material & its catalog/asset references.",
        "Planned Quantity / UOM, Planned Cost / Currency — the estimate.",
        "Buyer, Expenditure Type (PPM costing), Inventory Org, Destination Type (Inventory vs Expense), Strategy Objective, Requested Delivery Date, Enable Expediting, Status.",
    ]),
    ("Actions", ["Add, Duplicate, Ready for Procurement (gates PR/PO), Export, Import (Excel bulk load), Gantt (timeline), Detach (full grid), Item Creation."]),
    ("APIs", [
        "ORDS: getPDSCPlanDetails (lines), postPDSCPlanDetails (save/insert/update/ready), getPDSCGetProjectByBU, getPDSCGetTaskByProject, getPDSCItemDetails, getPDSCItemCategories, getPDSCBuyerDetails, getPDSCSupplierDetails/Email, getPDSCEXPTypes, getPDSCGetInvOrgsByBU, getPDSCGetUOMCodes, getPDSCItemOnHand.",
        "FUSION (dev20): getProjects, getProcurementAgents-Buyer, getCurrenciesLOV, getLineTypes, getExpenditureTypesLOV, getInventoryOrganizationsLOV; POST_SupplierNegotiations.",
        "OIC: PDSC_OIC PDSC_ITEMS_LOV_SYNC (item LOV sync).",
    ]),
])

screen_slide("3. Procurement Execution", "02_procurement_execution.png", [
    ("Purpose", ["Run procurement from ready plan lines: create Negotiations (RFQ), Requisitions and POs; keep them synced with Fusion."]),
    ("Each field & its meaning", [
        "Project Number / Business Unit / Project Organization — scope the plan lines (same as Plan).",
        "Plan Line Number — pick the specific line(s) to procure.",
        "Critical — filter to critical lines.",
        "Smart Search — find by RFQ / PR / PO number.",
        "Actions (combo) — choose the operation to run on the selected lines.",
        "Grid: Plan Line #, Task #/Name, Line Type, Item, Item On Hand, Category + Requisition / PO / Negotiation links per line.",
    ]),
    ("Actions & APIs", [
        "Actions: Create Requisition, Submit Requisition, Create PO, Create Negotiation, Refresh ERP.",
        "FUSION: postPurchaseRequisitions, postRequisitionProcessingRequests(+ProcessRequest), AddLinesToRFQ, POST_DraftPurchaseOrder, Submit_PO, POST_SupplierNegotiations.",
        "ORDS: getPDSCExecuteDetails, getPDSCGetReqDetailsForExec / PODetails, getPDSCPreparerRequesterDetails.   OIC: RefreshERP, FORECAST_FBDI.",
    ]),
])

screen_slide("4. Cost Tracker", "03_cost_tracker.png", [
    ("Purpose", ["Compare PLANNED budget vs ACTUAL purchase cost per item / project (read-only dashboard)."]),
    ("Each field & its meaning", [
        "Filters: Project Number/Name, Business Unit, Project Organization, PO Number, Supplier, Task, Item Number, Item Category.",
        "Grid (Plan Lines): Task #/Name, Item # / Description, Item Category, Supplier, Buyer, PO Number — with planned vs actual cost columns.",
        "Use it to answer: 'are we over/under budget on this item/PO/task?'",
    ]),
    ("APIs", [
        "ORDS: getPDSCCostTracker (+ Supplier/ItemNum/ItemCat LOVs), getPDSCGetProjectByBU, getPDSCGetOrgbyBU, getPDSCProjectDetails, getPDSCItemDetails, getPDSCSupplierDetails, getPDSCMaterialTrialAllocPO.   FUSION/OIC: none (read-only ATP cache).",
    ]),
])

screen_slide("5. Delivery Tracker", "05_delivery_tracker.png", [
    ("Purpose", ["Monitor PO delivery timelines — planned vs promised vs actual dates per PO schedule."]),
    ("Each field & its meaning", [
        "Filters: Project Number/Name, Business Unit, Project Organization, PO Number, Supplier, Task, Item Number, Item Category.",
        "Grid: Task #/Name, PO Number (expandable to schedules), Item / Description, Line Type, Line Status, Buyer, PO Status, schedule dates.",
        "Line Status / PO Status — e.g. OPEN / INCOMPLETE — the live state of the PO line.",
    ]),
    ("APIs", [
        "ORDS: getPDSCDeliveryTracker (+ getPDSCDeliveryTrackerPO), getPDSCGetProjectByBU, getPDSCGetTaskByProject, getPDSCProjectDetails, getPDSCCostTrackerSupplierLOV, getPDSCMaterialTrialAllocPO.   FUSION/OIC: none.",
    ]),
])

screen_slide("6. Expedite Workbench", "04_expedite_workbench.png", [
    ("Purpose", ["Manage all PRE-RECEIPT activity per PO line: supplier communication, documents, holds, and schedule dates."]),
    ("Each field & its meaning", [
        "Filters: Project Number, BU, Project Org, PO Number, Supplier, Task, Item Number, Item Category, Critical, Enable Expediting, PO Activities Assignee.",
        "Grid (PO Schedules): Communication (email log), Documents (attachments), Task #/Name, PO Number, Execution Project Name, Status, PO Activities (View), Item.",
    ]),
    ("Actions & APIs", [
        "Actions: Create Execution Project, Export, Hold / Release Hold, send email.",
        "ORDS: getPDSCExpediteWorkbench(+post), getPDSCExpediteDocuments, getPDSCCommunicationLog(+post), getPDSCPOAdditonalDetails(+post).",
        "FUSION: HOLD-PO / removeHold, PoOnHold / removePOHold, POST_DraftPurchaseOrder (attachments).   OIC: PDSC_OIC MAIL_NOTIFICATION.",
    ]),
])

screen_slide("7. Receiving (Material Trial Allocation)", "06_receiving.png", [
    ("Purpose", ["Receive material directly in ProcureRite; the receipt syncs to Oracle Inventory in real time."]),
    ("Each field & its meaning", [
        "Filters: Project Number/Name, Business Unit, PO Number, Item Number.",
        "Grid: Action, PO Number, Line Number, Status, Item / Description, Task #/Name, Supplier.",
        "Create Receipt wizard -> enter qty -> generates a Receipt Number; inventory updated.",
    ]),
    ("APIs", [
        "ORDS: getPDSCMaterialAlloc, getPDSCGetItemsMaterialAlloc, getPDSCMaterialTrialAllocPO, getPDSCGetReceiptDetailsForExec(+post).",
        "FUSION: Create_Receipt postReceivingReceiptRequests (+ ReciptErrors), dev20 getBuyerId.",
    ]),
])

screen_slide("8. Change History (Audit)", "07_change_history.png", [
    ("Purpose", ["Read-only audit trail of every change to a project's plan lines."]),
    ("Each field & its meaning", [
        "Filters: Project Number, Plan Line Number.",
        "Grid: Item / Description, Item Category, Task #/Name, Expenditure Type, Line Type, Status, Buyer — the state captured at each change.",
    ]),
    ("APIs", ["ORDS: getPDSCPlanDetailsAuditLog, getPDSCPlanLineNumLOV.   (No Fusion/OIC.)"]),
])

screen_slide("9. Supply Plan Exceptions", "08_supply_plan_exceptions.png", [
    ("Purpose", ["Surfaces supply risks for planners — e.g. 'Demand at Risk due to insufficient Lead time' (material won't arrive before it's needed)."]),
    ("Each field & its meaning", [
        "Exception Type — the risk category (header).",
        "Item, Warehouse, Project, Task — what & where.",
        "Order Quantity — qty needed.   Need by Date — when required.   Material Available date — when it can actually arrive (gap = risk).",
    ]),
    ("APIs", ["ORDS: ProcureRite supply-plan-exceptions dataset (PDSC read).  (Confirm exact operation id in services.)"]),
])

screen_slide("10. Oracle Requisition Details (view + sync)", "09_oracle_requisition_details.png", [
    ("Purpose", ["View a Fusion Purchase Requisition that ProcureRite created/synced, with its live document status."]),
    ("Each field & its meaning", [
        "Filters: Project Number, Requisition Number.   '****Last Refreshed On' = last sync time.",
        "Header: Requisition #, Requisition/Approval Amount, Business Unit, Created By, Description, Creation/Submission/Approved Date, Document Status (e.g. APPROVED), Active Requisition Flag, Currency Code.",
        "Lines: Line #, Line Type, Item / Description, Item Revision, Category Name, UNSPSC, Quantity, UOM.",
    ]),
    ("Actions & APIs", [
        "Actions: View, View Requisition, Sync.",
        "ORDS: getPDSCPRViewOnlyForm, getPDSCProjectDetails.   FUSION: getCurrenciesLOV, getProjects.   OIC: RefreshERP (Sync).",
    ]),
])

screen_slide("11. Oracle Purchase Order Details (view + sync)", "10_oracle_purchase_order_details.png", [
    ("Purpose", ["View a Fusion Purchase Order synced to ProcureRite. ('No Data Found' = PO not synced yet -> run Sync.)"]),
    ("Each field & its meaning", [
        "Filters: Project Number, PO Number.",
        "Lines: Line #, Line Type, Line Status, Item / Description, Quantity, UOM, Unit Price, Ordered Amount.",
    ]),
    ("Actions & APIs", [
        "Actions: Edit PO, Sync.",
        "ORDS: getPDSCPOViewOnlyForm, getPDSCMaterialTrialAllocPO.   OIC: RefreshERP (Sync).",
    ]),
])

screen_slide("12. Admin (Application Maintenance)", "11_admin.png", [
    ("Purpose", ["Configure app behaviour and defaults per Business Unit."]),
    ("Each field & its meaning", [
        "Business Unit (required) — the BU these settings apply to.",
        "Show Item On Hand — toggles the on-hand column on the Plan grid.",
        "Template For Execution Project — default PPM template used when creating an execution project.",
        "DeepLink Instance — Fusion instance URL used for deep links into Oracle.",
        "Purchase Requisition / Purchase Order / Receipt / RFQ (collapsibles) — default values for each document type.",
        "Enable Item Creation Page — shows/hides the Item Creation menu.",
    ]),
    ("Actions & APIs", [
        "Actions: Search, Save.",
        "ORDS: getPDSCAppMaintenance, postPDSCAppMaintenance.   FUSION: getLineTypes, getGenericLookups, getPriceBreakType, getProjectTemplatesLOV2.",
    ]),
])

screen_slide("13. Item Creation", "12_item_creation.png", [
    ("Purpose", ["Create a brand-new item in Oracle Fusion PIM so it can be used in a procurement plan."]),
    ("Each field & its meaning (all required)", [
        "Business Unit — owning BU.   Organization — the inventory/item org the item is created in.",
        "Life cycle Phase — PIM lifecycle (e.g. Design/Production).   Template — item template that seeds attributes.",
        "Item Number — the new item's number.   Description — item description.",
        "Status — item status (new items start Draft, then promoted).   UOM — primary unit of measure.",
    ]),
    ("Actions & APIs", [
        "Actions: Create Item, Reset.",
        "FUSION: postItemsV2 (create in PIM), getUnitsOfMeasure.   ORDS: postPDSCCreateItem (log/link).",
    ]),
])

text_slide("14. Suggested demo flow (talking track)", [
    ("Tell the project-driven story end to end", [
        "1. Project Procurement Plan -> pick project (smart search) -> header auto-fills -> Add/Duplicate lines -> Ready for Procurement.",
        "2. Procurement Execution -> create Requisition / PO from ready lines -> Refresh ERP.",
        "3. Oracle Requisition / PO Details -> Sync -> show live Fusion document status.",
        "4. Expedite Workbench -> log communication, place a Hold, attach a document.",
        "5. Receiving -> create a receipt -> Receipt Number generated, inventory updated.",
        "6. Cost Tracker & Delivery Tracker -> planned vs actual cost and dates.",
        "7. Change History (audit), Supply Plan Exceptions (risk), Item Creation & Admin (setup).",
    ]),
    ("If asked which API", [
        "Lists/LOVs & ProcureRite data = ORDS;  create/submit documents = Fusion REST;  Refresh/Sync & emails = OIC.",
        "Trackers (Cost/Delivery/Change History/Supply Exceptions) are pure ORDS reads; action screens add Fusion writes (+OIC sync).",
    ]),
])

out = r"C:/Users/SaicharanVadlakonda/Downloads/ProcureRite_Demo_Guide_v2.pptx"
prs.save(out)
print("SAVED:", out, "slides:", len(prs.slides._sldIdLst))
