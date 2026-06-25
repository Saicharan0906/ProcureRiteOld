# -*- coding: utf-8 -*-
"""ProcureRite — plain 'what each screen does' deck (no APIs, no field lists)."""
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import MSO_ANCHOR

TEAL = RGBColor(0x2E, 0x4D, 0x4F); WHITE = RGBColor(0xFF, 0xFF, 0xFF); DARK = RGBColor(0x26, 0x32, 0x3C)
prs = Presentation(); prs.slide_width = Inches(13.333); prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]; SW, SH = prs.slide_width, prs.slide_height


def title_slide(title, subtitle):
    s = prs.slides.add_slide(BLANK)
    bg = s.shapes.add_shape(1, 0, 0, SW, SH); bg.fill.solid(); bg.fill.fore_color.rgb = TEAL; bg.line.fill.background()
    tb = s.shapes.add_textbox(Inches(0.9), Inches(2.4), Inches(11.5), Inches(2.4)).text_frame; tb.word_wrap = True
    r = tb.paragraphs[0].add_run(); r.text = title; r.font.size = Pt(42); r.font.bold = True; r.font.color.rgb = WHITE
    p = tb.add_paragraph(); rr = p.add_run(); rr.text = subtitle; rr.font.size = Pt(19); rr.font.color.rgb = RGBColor(0xD7, 0xE3, 0xE5)


def slide(title, blocks, body_pt=15):
    s = prs.slides.add_slide(BLANK)
    bar = s.shapes.add_shape(1, 0, 0, SW, Inches(0.95)); bar.fill.solid(); bar.fill.fore_color.rgb = TEAL; bar.line.fill.background()
    tt = s.shapes.add_textbox(Inches(0.5), Inches(0.12), Inches(12.3), Inches(0.7)).text_frame; tt.vertical_anchor = MSO_ANCHOR.MIDDLE
    tr = tt.paragraphs[0].add_run(); tr.text = title; tr.font.size = Pt(25); tr.font.bold = True; tr.font.color.rgb = WHITE
    box = s.shapes.add_textbox(Inches(0.6), Inches(1.2), Inches(12.1), Inches(6.0)).text_frame; box.word_wrap = True
    first = True
    for heading, lines in blocks:
        hp = box.paragraphs[0] if first else box.add_paragraph(); first = False
        hr = hp.add_run(); hr.text = heading; hr.font.size = Pt(15); hr.font.bold = True; hr.font.color.rgb = TEAL
        hp.space_before = Pt(8); hp.space_after = Pt(2)
        for ln in lines:
            bp = box.add_paragraph(); bp.level = 1
            r = bp.add_run(); r.text = "• " + ln; r.font.size = Pt(body_pt); r.font.color.rgb = DARK
            bp.space_after = Pt(3)


title_slide("ProcureRite — What Each Screen Does",
            "A plain-language walkthrough of every screen and its job in the project procurement flow.")

slide("The big picture", [
    ("What ProcureRite is", [
        "A project-driven procurement app: instead of buying materials ad-hoc, you PLAN what each project task needs, then BUY it, CHASE it with the supplier, RECEIVE it, and TRACK delivery & cost — all tied back to the project.",
        "It sits on top of Oracle and automates the manual work of raising requisitions and purchase orders against project tasks.",
    ]),
    ("The journey (left to right)", [
        "Plan the materials  ->  Execute the purchasing  ->  Expedite with suppliers  ->  Receive the goods  ->  Track delivery & cost.",
        "Around it: view Oracle Requisitions / POs, see Change History, catch Supply risks, create new Items, and set Admin options.",
    ]),
])

slide("1. Project Procurement Plan  —  where it all starts", [
    ("What this screen does", [
        "The Project Manager picks a project and builds the list of materials needed for each task (each row = one 'plan line').",
        "For every line you capture what item, how many, estimated cost, when it's needed, who buys it, and the likely supplier.",
        "Lines begin as DRAFT. When the plan is final you mark them 'Ready for Procurement' — that releases them to be bought.",
    ]),
    ("When you use it", ["At the start — to turn a project's requirements into a concrete, costed material plan."]),
    ("Things you can do", ["Add a line, Duplicate a similar line, Import from Excel (bulk), Export, view the Gantt timeline, mark Ready for Procurement."]),
])

slide("2. Procurement Execution  —  turn the plan into real purchasing", [
    ("What this screen does", [
        "Takes the 'Ready for Procurement' plan lines and turns them into real purchasing documents in Oracle.",
        "You select the line(s), then choose what to do from the Actions menu (top-right of the grid).",
    ]),
    ("What the Actions menu does", [
        "Purchase Requisition — raise an internal request to buy the selected material.",
        "Purchase Order — create the actual purchase order to the supplier.",
        "Negotiation (RFQ) — invite suppliers and collect competitive quotes before buying, then award the winner.",
        "Refresh ERP Details — pull the latest status of the requisitions / purchase orders back from Oracle.",
        "Initiate Supply Plan — send the project's material demand into supply planning, so any shortfalls show up on the Supply Plan Exceptions screen.",
    ]),
])

slide("3. Cost Tracker  —  the budget dashboard", [
    ("What this screen does", [
        "Compares PLANNED cost vs ACTUAL purchase cost for each item, PO, task and supplier.",
        "Lets you instantly see where the project is over or under budget on materials.",
    ]),
    ("When you use it", ["Anytime you need a cost / budget health-check; great for status reviews."]),
    ("Things you can do", ["Filter (project, supplier, PO, item...), Search, Export. (Read-only — no editing.)"]),
])

slide("4. Delivery Tracker  —  the schedule dashboard", [
    ("What this screen does", [
        "Tracks each Purchase Order's delivery timeline — planned vs promised vs actual dates — plus the PO/line status.",
        "Shows at a glance what's on time and what's slipping, so you can chase the at-risk ones.",
    ]),
    ("When you use it", ["To monitor whether materials will arrive when the project needs them."]),
    ("Things you can do", ["Filter, Search, Export. (Read-only.)"]),
])

slide("5. Expedite Workbench  —  chase the supplier before goods arrive", [
    ("What this screen does", [
        "The pre-receipt control room for each PO line: keep suppliers on track and resolve issues before delivery.",
        "Watch the shipment schedule, attach documents (drawings / specs), and put a line on HOLD if there's a problem — RELEASE it once resolved.",
        "Two built-in tools make this powerful: Communication History and PO Activities (next slide).",
    ]),
    ("When you use it", ["Between ordering and receiving — to actively manage suppliers and protect the schedule."]),
    ("Things you can do", ["Hold / Release Hold, Export, open Communication History, open PO Activities, Create Execution Project."]),
])

slide("5b. Expedite Workbench  —  its two tracking tools", [
    ("Communication History (the 'paper trail' with the supplier)", [
        "A running log of every email and note exchanged with the supplier for a PO line.",
        "You can 'Add Note' or 'Send Email' (with attachments) to the supplier right from here.",
        "Keeps all supplier correspondence in one place, tied to the PO — so nothing gets lost.",
    ]),
    ("PO Activities (the milestone checklist)", [
        "A checklist of the steps to get each PO line delivered — e.g. Required At Site, Inspection At Site, Inspection At Vendor, Fabrication Scheduled, Document Approved.",
        "Each activity has an owner (Assignee), a Planned date, a Status (e.g. WIP), and the Actual date once done.",
        "Lets the expeditor see which milestones are complete and which are slipping — the heart of expediting.",
    ]),
])

slide("6. Receiving (Material Trial Allocation)  —  record that material arrived", [
    ("What this screen does", [
        "Where you record receipt of material directly in ProcureRite.",
        "Search the PO, enter the quantity received, and create a Receipt — it updates Oracle Inventory in real time and generates a Receipt Number.",
        "No need to switch into Oracle to receive.",
    ]),
    ("When you use it", ["When goods physically arrive at the site / warehouse."]),
    ("Things you can do", ["Search the PO line, Create Receipt (wizard)."]),
])

slide("7. Change History  —  the audit trail", [
    ("What this screen does", [
        "Shows every change made to a project's plan lines — the state of each line as it was edited over time.",
        "Gives a complete trail for costing accuracy, reviews and compliance.",
    ]),
    ("When you use it", ["To investigate 'who changed what, when' on a plan, or for audit."]),
    ("Things you can do", ["Filter by Project / Plan Line, Search, Export. (Read-only.)"]),
])

slide("8. Supply Plan Exceptions  —  the early-warning list", [
    ("What this screen does", [
        "Flags supply RISKS to planners before they become problems.",
        "Example: 'Demand at Risk due to insufficient Lead time' — the material can't arrive before the project needs it (need-by date is earlier than the date it can be available).",
        "It's populated when you run 'Initiate Supply Plan' from Procurement Execution.",
    ]),
    ("When you use it", ["Proactively — to spot and fix material shortfalls early."]),
    ("Things you can do", ["Review the exceptions (item, warehouse, project, task, need-by vs available date)."]),
])

slide("9. Oracle Requisition Details  —  live view of a requisition", [
    ("What this screen does", [
        "A read-and-sync window into a Purchase Requisition that lives in Oracle.",
        "Look up a requisition by number and see its header (amount, dates, approval status) and its lines.",
        "'Sync' refreshes the latest status straight from Oracle ('Last Refreshed On' shows when).",
    ]),
    ("When you use it", ["To check a requisition's current status without logging into Oracle."]),
    ("Things you can do", ["Search, View, Sync."]),
])

slide("10. Oracle Purchase Order Details  —  live view of a PO", [
    ("What this screen does", [
        "A read-and-sync window into a Purchase Order in Oracle.",
        "Look up a PO and see its lines (quantity, unit price, status, ordered amount).",
        "'Sync' pulls the latest from Oracle. ('No Data Found' just means it hasn't been synced yet.)",
    ]),
    ("When you use it", ["To check a PO's current status / lines without logging into Oracle."]),
    ("Things you can do", ["Search, Edit PO, Sync."]),
])

slide("11. Admin (Application Maintenance)  —  the settings screen", [
    ("What this screen does", [
        "Lets an administrator configure how the app behaves, per Business Unit.",
        "Examples: show the on-hand column, set the default template for execution projects, set the Oracle deep-link, and enable/disable the Item Creation page.",
        "Also holds defaults for Purchase Requisition, Purchase Order, Receipt and RFQ.",
    ]),
    ("When you use it", ["Once during setup, and whenever defaults/toggles need changing."]),
    ("Things you can do", ["Pick a Business Unit, change settings, Save."]),
])

slide("12. Item Creation  —  add a new item to Oracle", [
    ("What this screen does", [
        "Creates a brand-new item directly in Oracle's catalog so it can be used on a plan.",
        "You provide the basics (business unit, organization, template, item number, description, unit of measure).",
        "New items start in Draft and are then promoted; once created they appear in the item dropdowns on the Plan.",
    ]),
    ("When you use it", ["When the material you need to plan doesn't exist in Oracle yet."]),
    ("Things you can do", ["Fill the required fields, Create Item, Reset."]),
])

# -------- Worked example (plain, no system tags) --------
slide("Worked example — 'a day in the life of one material'", [
    ("The scenario", [
        "An EPC contractor, BuildWell, is delivering the 'Subsea Tie-Back & Pipeline Installation' project.",
        "For task 5.1 they need 5 x Pipe Clamps, ~USD 1,200 each, from supplier Subsea Supplies Co, required by 31-Aug.",
    ]),
    ("We follow that ONE requirement through the screens", [
        "Watch it move: plan it -> spot the risk -> buy it -> chase it -> receive it -> track cost & delivery.",
    ]),
])

slide("The journey — part 1: plan -> buy", [
    ("1. Project Procurement Plan", ["The engineer plans a line: project Subsea Tie-Back, task 5.1, item Pipe Clamp, qty 5, cost 1,200, supplier Subsea Supplies Co, need-by 31-Aug. Starts Draft, then 'Ready for Procurement'."]),
    ("2. Supply Plan Exceptions", ["The clamps can only arrive 5-Sep but are needed 31-Aug -> ProcureRite flags 'Demand at Risk due to insufficient Lead time' so the team acts early."]),
    ("3. Procurement Execution", ["From the Actions menu the buyer runs a Negotiation (RFQ) to get quotes, then creates a Purchase Requisition and Purchase Order to the supplier, and uses Refresh ERP Details to confirm."]),
])

slide("The journey — part 2: chase -> receive -> track", [
    ("4. Expedite Workbench", ["The buyer logs emails to the supplier in Communication History, attaches the clamp spec, and tracks PO Activities (Inspection At Vendor, Required At Site = 31-Aug) with planned vs actual dates. If the supplier slips -> Hold; once fixed -> Release."]),
    ("5. Receiving", ["The clamps arrive; the team enters 'received 5' and creates a Receipt -> inventory updates and a Receipt Number is generated."]),
    ("6. Delivery & Cost Tracker", ["Delivery Tracker shows whether the expediting recovered the gap (promised vs actual). Cost Tracker shows planned 5 x 1,200 = USD 6,000 vs the actual invoiced cost."]),
    ("In one sentence", ["ProcureRite let BuildWell plan the clamps against the task, spot the lead-time risk, buy them, expedite & receive them, and track cost & delivery — all tied to the project."]),
])

slide("Things you'll see on every screen", [
    ("Common elements", [
        "Project Number / filters + Search and Reset — scope what you're looking at.",
        "Enable Trace / Trace ID — a debug switch used for troubleshooting.",
        "Export — download the grid to Excel.",
        "The teal banner & project context (BU, Org, Manager, dates) — everything is tied to a project.",
    ]),
    ("One-line summary of the whole app", [
        "Plan the need  ->  Buy it  ->  Chase it  ->  Receive it  ->  Track cost & delivery — with Oracle Req/PO views, audit, risk alerts, item creation and admin around it.",
    ]),
])

out = r"C:/Users/SaicharanVadlakonda/Downloads/ProcureRite_Screens_Explained_v3.pptx"
prs.save(out)
print("SAVED:", out, "slides:", len(prs.slides._sldIdLst))
