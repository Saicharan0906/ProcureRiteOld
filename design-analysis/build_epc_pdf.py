# -*- coding: utf-8 -*-
"""ProcureRite explained with an EPC worked example -> PDF."""
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
                                ListFlowable, ListItem, HRFlowable)
from reportlab.lib.enums import TA_LEFT

TEAL = HexColor("#2E4D4F")
ORDSC = HexColor("#1A4F8A")
FUSC = HexColor("#15683A")
OICC = HexColor("#9A5200")
GRAY = HexColor("#26323C")

styles = getSampleStyleSheet()
H1 = ParagraphStyle("H1", parent=styles["Title"], textColor=TEAL, fontSize=22, spaceAfter=4, alignment=TA_LEFT)
SUB = ParagraphStyle("SUB", parent=styles["Normal"], textColor=HexColor("#55626d"), fontSize=11, spaceAfter=10)
H2 = ParagraphStyle("H2", parent=styles["Heading2"], textColor=TEAL, fontSize=14, spaceBefore=12, spaceAfter=4)
STEP = ParagraphStyle("STEP", parent=styles["Heading3"], textColor=TEAL, fontSize=12, spaceBefore=9, spaceAfter=2)
BODY = ParagraphStyle("BODY", parent=styles["Normal"], textColor=GRAY, fontSize=10.5, leading=15, spaceAfter=3)
BL = ParagraphStyle("BL", parent=BODY, leftIndent=12, spaceAfter=2)

doc = SimpleDocTemplate(r"C:/Users/SaicharanVadlakonda/Downloads/ProcureRite_EPC_Example.pdf",
                        pagesize=A4, topMargin=16 * mm, bottomMargin=14 * mm,
                        leftMargin=16 * mm, rightMargin=16 * mm,
                        title="ProcureRite - EPC Worked Example")
F = []


def para(t, st=BODY):
    F.append(Paragraph(t, st))


def bullets(items):
    F.append(ListFlowable([ListItem(Paragraph(i, BL), leftIndent=10) for i in items],
                          bulletType="bullet", start="square", bulletColor=TEAL))


def rule():
    F.append(Spacer(1, 4)); F.append(HRFlowable(width="100%", color=HexColor("#D9DEE3"), thickness=0.6)); F.append(Spacer(1, 2))


# ---- Title ----
para("ProcureRite — explained with an EPC example", H1)
para("How an Engineering–Procurement–Construction (EPC) firm uses ProcureRite on top of Oracle Fusion ERP — "
     "followed through every screen with one real material requirement.", SUB)

para("ProcureRite in one line (for an EPC firm)", H2)
para("An EPC company wins a big build (a plant, a pipeline, a platform). It must buy thousands of materials, "
     "each tied to a specific <b>project task</b>, on time and on budget. ProcureRite lets the team "
     "<b>plan</b> those materials against the project, <b>buy</b> them in Oracle, <b>chase &amp; receive</b> them, and "
     "<b>track</b> cost &amp; delivery — while Oracle Fusion does the actual purchasing underneath.")

rule()
para("The scenario", H2)
para("<b>Customer:</b> BuildWell EPC — an EPC contractor that already runs Oracle Fusion ERP.")
para("<b>Project:</b> &lsquo;Subsea Tie-Back &amp; Pipeline Installation&rsquo; (an offshore build).")
para("<b>The need:</b> for task <b>5.1</b> (pipeline hook-up) the engineer needs <b>5 × Pipe Clamps</b>, "
     "about <b>USD 1,200 each</b>, from supplier <b>Subsea Supplies Co</b>, required by <b>31-Aug-2025</b>.")
para("We now follow that ONE requirement through ProcureRite, screen by screen. "
     "Each step shows which system does the work:", BODY)
bullets([
    '<font color="#1A4F8A"><b>ORDS</b></font> = ProcureRite\'s own database (the plan, trackers, audit) — fast, cached.',
    '<font color="#15683A"><b>FUSION</b></font> = Oracle Fusion direct REST — the real documents (item, requisition, PO, receipt).',
    '<font color="#9A5200"><b>OIC</b></font> = Oracle Integration — &lsquo;Refresh/Sync&rsquo; status and supplier emails.',
])

rule()
para("The journey — step by step", H2)

para("Step 0 — Item Creation  (only if the clamp isn't in Oracle yet)", STEP)
para("If &lsquo;Pipe Clamp&rsquo; doesn\'t exist in Oracle\'s catalog, the team creates it here (Business Unit, org, "
     "template, item number, UOM…). It\'s created in <b>Oracle PIM</b> and becomes selectable on the plan. "
     '&nbsp;<font color="#15683A"><b>[FUSION]</b></font>')

para("Step 1 — Project Procurement Plan  (plan the need)", STEP)
para("The engineer opens the project &lsquo;Subsea Tie-Back&rsquo;, and adds a <b>plan line</b>: Task = 5.1, "
     "Item = Pipe Clamp, Qty = 5, Planned Cost = 1,200, Supplier = Subsea Supplies Co, Need-by = 31-Aug-2025. "
     "It starts as <b>Draft</b>; once final the engineer clicks <b>Ready for Procurement</b> to release it for buying. "
     '&nbsp;<font color="#1A4F8A"><b>[ORDS]</b></font>')

para("Step 2 — Supply Plan Exceptions  (early warning)", STEP)
para("ProcureRite notices the clamps can only be available <b>5-Sep-2025</b>, but they are needed <b>31-Aug-2025</b> — "
     "a 5-day shortfall. It flags <b>&lsquo;Demand at Risk due to insufficient Lead time&rsquo;</b> so the planner can act "
     "early (expedite, or re-sequence the task). &nbsp;<font color=\"#1A4F8A\"><b>[ORDS]</b></font>")

para("Step 3 — Procurement Execution  (actually buy it)", STEP)
para("The buyer selects the ready line and creates the real documents in Oracle Fusion: optionally an <b>RFQ</b> "
     "(negotiation) to get quotes, then a <b>Purchase Requisition</b>, then a <b>Purchase Order</b> to Subsea Supplies Co. "
     "<b>Refresh ERP</b> brings the latest status back. "
     '&nbsp;<font color="#15683A"><b>[FUSION]</b></font> <font color="#9A5200"><b>[OIC]</b></font>')

para("Step 4 — Oracle Requisition / PO Details  (confirm in Oracle)", STEP)
para("The buyer looks up the new Requisition/PO number and clicks <b>Sync</b> to see the live Fusion status "
     "(e.g. <b>APPROVED</b>), amounts and lines — without logging into Oracle. "
     '&nbsp;<font color="#1A4F8A"><b>[ORDS]</b></font> <font color="#9A5200"><b>[OIC]</b></font>')

para("Step 5 — Expedite Workbench  (chase the supplier)", STEP)
para("Because this line is time-critical, the buyer emails Subsea Supplies Co, attaches the subsea clamp "
     "spec drawing, and pushes for an earlier ship date. If the supplier slips, the line goes on <b>Hold</b>; "
     "once resolved, <b>Release Hold</b>. "
     '&nbsp;<font color="#1A4F8A"><b>[ORDS]</b></font> <font color="#15683A"><b>[FUSION]</b></font> <font color="#9A5200"><b>[OIC]</b></font>')

para("Step 6 — Receiving  (goods arrive)", STEP)
para("The clamps reach the supply base. The team searches the PO, enters &lsquo;received 5&rsquo;, and clicks "
     "<b>Create Receipt</b> — a Receipt Number is generated and <b>Oracle Inventory updates in real time</b>. "
     '&nbsp;<font color="#15683A"><b>[FUSION]</b></font>')

para("Step 7 — Delivery Tracker  (did we recover the gap?)", STEP)
para("Shows planned vs promised vs <b>actual</b> delivery dates for the PO — so BuildWell can see whether the "
     "expediting recovered the 5-day shortfall. &nbsp;<font color=\"#1A4F8A\"><b>[ORDS]</b></font>")

para("Step 8 — Cost Tracker  (on budget?)", STEP)
para("Planned = 5 × 1,200 = <b>USD 6,000</b>, shown next to the <b>actual</b> invoiced cost — instant budget check "
     "for this item / PO / task. &nbsp;<font color=\"#1A4F8A\"><b>[ORDS]</b></font>")

para("Step 9 — Change History  (audit)", STEP)
para("Every edit to that plan line (e.g. qty raised 5 → 8 after a design change) is logged with who &amp; when — "
     "a full trail for costing and compliance. &nbsp;<font color=\"#1A4F8A\"><b>[ORDS]</b></font>")

rule()
para("The takeaway", H2)
para("<b>One sentence:</b> ProcureRite let BuildWell EPC <b>plan</b> the 5 pipe clamps against project task 5.1, "
     "spot the <b>lead-time risk</b> early, <b>buy</b> them as a real Oracle requisition/PO, <b>expedite &amp; receive</b> "
     "them, and <b>track</b> the cost and delivery — all tied to the project, with Oracle Fusion doing the real purchasing.")
para("<b>Why an EPC firm cares:</b> on a build, a single late or over-budget material can stall a whole task. "
     "ProcureRite gives material-level visibility and control against the project plan, instead of chasing "
     "spreadsheets and logging into Oracle for every step.")

# small system table
para(" ", BODY)
data = [["Step / Screen", "System that does the work"],
        ["Item Creation", "Fusion (PIM)"],
        ["Project Procurement Plan", "ORDS"],
        ["Supply Plan Exceptions", "ORDS"],
        ["Procurement Execution (Req/PO/RFQ)", "Fusion + OIC"],
        ["Oracle Req / PO Details (Sync)", "ORDS + OIC"],
        ["Expedite Workbench", "ORDS + Fusion + OIC"],
        ["Receiving", "Fusion (Inventory)"],
        ["Delivery / Cost Tracker, Change History", "ORDS (read-only)"]]
t = Table(data, colWidths=[95 * mm, 75 * mm])
t.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, 0), TEAL),
    ("TEXTCOLOR", (0, 0), (-1, 0), HexColor("#FFFFFF")),
    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
    ("FONTSIZE", (0, 0), (-1, -1), 9.5),
    ("GRID", (0, 0), (-1, -1), 0.4, HexColor("#D9DEE3")),
    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [HexColor("#FFFFFF"), HexColor("#F2F5F6")]),
    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ("LEFTPADDING", (0, 0), (-1, -1), 6),
]))
F.append(t)

doc.build(F)
print("SAVED: C:/Users/SaicharanVadlakonda/Downloads/ProcureRite_EPC_Example.pdf")
