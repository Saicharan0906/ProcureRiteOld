# -*- coding: utf-8 -*-
"""ProcureRite integration workbook - built DIRECTLY from the authoritative
Requirements Metadata pack (Pages/Integrations/Actions/Fields/Rules/Personas)
joined with the OIC/BIP->ATP-table map and the actual REST endpoints.
Goal: an exact, screen-wise BIP/OIC/ORDS reference."""
import openpyxl
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

DESIGN = r"C:/Users/SaicharanVadlakonda/Downloads/PAAS-ProcureRite/PAAS-ProcureRite/Design Documentation/ProcureRite_Requirements_Metadata.xlsx"
TECH = r"C:/Users/SaicharanVadlakonda/Downloads/PAAS-ProcureRite/PAAS-ProcureRite/Technical Documentation/ProcureRite_VBCS_OIC_BIP_ORDS_ATP_Details.xlsx"
OUT = r"C:/Users/SaicharanVadlakonda/Downloads/ProcureRite_Integration_Map_v3.xlsx"

TEAL = "FF2E4D4F"
HEADW = Font(bold=True, color="FFFFFFFF", size=11)
HEADFILL = PatternFill("solid", fgColor=TEAL)
WRAP = Alignment(vertical="top", wrap_text=True)
THIN = Border(*[Side(style="thin", color="FFD9DEE3")] * 4)
LAYERFILL = {"ORDS": "FFE3ECF7", "Fusion REST": "FFE3F1E8", "OIC": "FFF7ECDD", "BIP": "FFF7ECDD"}


def s(v):
    return "" if v is None else str(v).replace(" ", " ").strip()


def read_sheet(wb, sheet, key0):
    """Return list of dict rows; header is the row whose first cell == key0."""
    ws = wb[sheet]
    rows = [[s(c) for c in r] for r in ws.iter_rows(values_only=True)]
    hi = next(i for i, r in enumerate(rows) if r and r[0] == key0)
    hdr = rows[hi]
    out = []
    for r in rows[hi + 1:]:
        if any(r) and r[0]:
            out.append({hdr[i]: (r[i] if i < len(r) else "") for i in range(len(hdr))})
    return hdr, out


wb_d = openpyxl.load_workbook(DESIGN, read_only=True, data_only=True)
_, PAGES = read_sheet(wb_d, "Pages", "page_id")
_, INTS = read_sheet(wb_d, "Integrations", "integration_id")
_, ACTS = read_sheet(wb_d, "Actions", "action_id")
_, FIELDS = read_sheet(wb_d, "Fields", "field_id")
_, RULES = read_sheet(wb_d, "Rules", "rule_id")
_, PERS = read_sheet(wb_d, "Personas", "persona_id")
_, PROCS = read_sheet(wb_d, "Processes", "process_id")

INTBYID = {i["integration_id"]: i for i in INTS}
PAGEBYID = {p["page_id"]: p for p in PAGES}


def layer_of(itype):
    t = (itype or "").lower()
    if "ords" in t:
        return "ORDS"
    if "fusion" in t or "saas" in t:
        return "Fusion REST"
    if "oic" in t:
        return "OIC"
    return itype


out = Workbook()


def sheet(name, headers, rows, widths, layercol=None):
    ws = out.create_sheet(name)
    for c, h in enumerate(headers, 1):
        cell = ws.cell(1, c, h); cell.font = HEADW; cell.fill = HEADFILL; cell.alignment = WRAP
    for r, row in enumerate(rows, 2):
        for c, val in enumerate(row, 1):
            cell = ws.cell(r, c, val); cell.alignment = WRAP; cell.border = THIN
        if layercol is not None:
            lv = row[layercol]
            if lv in LAYERFILL:
                for c in range(1, len(headers) + 1):
                    ws.cell(r, c).fill = PatternFill("solid", fgColor=LAYERFILL[lv])
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = w
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = "A1:%s%d" % (get_column_letter(len(headers)), len(rows) + 1)
    ws.row_dimensions[1].height = 26
    return ws


# ---------- 0. Overview ----------
ws = out.active; ws.title = "Overview"
ws["A1"] = "ProcureRite - Integration Map (exact, from Requirements Metadata pack v1.0.0)"
ws["A1"].font = Font(bold=True, size=15, color=TEAL)
ov = [
    "",
    "Three integration styles (architecture):",
    "  ORDS  - custom PDSC REST on the ATP database (most screen reads/writes).  Host: http://129.158.228.138:8080/ords/pdsc/PDSC",
    "  Fusion REST (Direct SaaS) - Oracle Fusion fscmRestApi 11.13.18.05 (live PR/PO/RFQ/Item/Receipt/Hold + some LOVs).",
    "  OIC - Oracle Integration flows (+ BI Publisher reports) that load/sync ATP tables and send email / FBDI.",
    "",
    "How data reaches a screen (the patterns):",
    "  A) BIP cache : OIC runs a BI Publisher report -> loads a RITE_PDSC_* table -> ORDS serves the screen (LOVs/master).",
    "  B) Live write: VBCS -> Fusion REST directly (create PR/PO/RFQ/Item/Receipt, Hold/Release).",
    "  C) ERP sync  : 'Refresh ERP' -> OIC PDSC_REQ_PO_REC_DETAILS -> writes RITE_PDSC_ORACLE_* -> ORDS view-only forms read them.",
    "",
    "Counts in this pack:  Pages = %d   Integrations = %d   Actions = %d   Fields = %d   Rules = %d   Personas = %d" % (
        len(PAGES), len(INTS), len(ACTS), len(FIELDS), len(RULES), len(PERS)),
    "",
    "Tabs:",
    "  Pages              - the 12 screens (route, personas, data sources, primary actions).",
    "  Screen-Integrations- per screen: every integration it uses, classified ORDS / Fusion REST / OIC (colour-coded).",
    "  Integrations       - the full INT-001..028 catalogue (type, endpoint, operation, auth, timeout).",
    "  Actions            - the 27 user/system actions -> page -> backend integration -> outcome.",
    "  Fields             - every field: source entity/attribute, type, LOV source (ORDS/Fusion/Static), sensitivity.",
    "  OIC-BIP jobs       - OIC integrations -> BI Publisher report -> ATP table.",
    "  REST endpoints     - the actual ORDS / Fusion / OIC URLs per screen field.",
    "  Rules / Personas   - validation rules and the role/access model.",
    "",
    "Colour key on Screen-Integrations & Integrations:  blue = ORDS,  green = Fusion REST,  amber = OIC.",
    "Source: ProcureRite_Requirements_Metadata.xlsx (Design) + ProcureRite_VBCS_OIC_BIP_ORDS_ATP_Details.xlsx (Technical).",
]
for i, t in enumerate(ov, 3):
    ws.cell(i, 1, t)
ws.column_dimensions["A"].width = 135

# ---------- 1. Pages ----------
rows = [[p["page_id"], p["page_name"], p["page_type"], p["module_name"], p["route_path"],
         p["primary_personas"], p["page_goal"], p["data_sources"], p["primary_actions"], p["notes"]]
        for p in PAGES]
sheet("Pages", ["Page ID", "Page", "Type", "Module", "Route", "Personas", "Goal",
                "Data sources (INT)", "Primary actions (ACT)", "Notes"],
      rows, [10, 30, 9, 14, 26, 18, 34, 22, 26, 46])

# ---------- 2. Screen <-> Integrations (the key screen-wise view) ----------
# integrations referenced by a page = data_sources + INTs used by that page's actions
act_int_by_page = {}
for a in ACTS:
    pg = a["invoking_page"]; ref = a["backend_service_ref"]
    if ref.startswith("INT-"):
        act_int_by_page.setdefault(pg, set()).add(ref)
rows = []
for p in PAGES:
    ints = []
    for tok in (p["data_sources"] + ";" + ";".join(sorted(act_int_by_page.get(p["page_id"], [])))).split(";"):
        tok = tok.strip()
        if tok.startswith("INT-") and tok not in ints:
            ints.append(tok)
    for it in ints:
        meta = INTBYID.get(it, {})
        rows.append([p["page_name"], it, meta.get("integration_name", ""),
                     layer_of(meta.get("integration_type", "")),
                     meta.get("endpoint_logical_name", ""), meta.get("operation_name", ""),
                     meta.get("notes", "")])
sheet("Screen-Integrations",
      ["Screen", "INT", "Integration", "Layer", "Endpoint (logical)", "Operation", "Notes"],
      rows, [28, 9, 28, 13, 30, 30, 44], layercol=3)

# ---------- 3. Integrations catalogue ----------
rows = [[i["integration_id"], i["integration_name"], layer_of(i["integration_type"]), i["direction"],
         i["target_system"], i["endpoint_logical_name"], i["operation_name"], i["auth_pattern"],
         i["timeout_ms"], i["notes"]] for i in INTS]
sheet("Integrations",
      ["INT", "Integration", "Layer", "Direction", "Target system", "Endpoint (logical)",
       "Operation", "Auth", "Timeout ms", "Notes"],
      rows, [9, 28, 13, 11, 24, 28, 30, 16, 10, 46], layercol=2)

# ---------- 4. Actions ----------
rows = []
for a in ACTS:
    ref = a["backend_service_ref"]; meta = INTBYID.get(ref, {})
    rows.append([a["action_id"], a["action_name"], a["action_type"],
                 PAGEBYID.get(a["invoking_page"], {}).get("page_name", a["invoking_page"]),
                 ref, layer_of(meta.get("integration_type", "")), meta.get("endpoint_logical_name", ""),
                 a["outcome_type"], a["success_message"], a["notes"]])
sheet("Actions",
      ["ACT", "Action", "Type", "Screen", "Backend (INT)", "Layer", "Endpoint", "Outcome",
       "Success msg", "Notes"],
      rows, [9, 26, 12, 26, 12, 12, 28, 13, 26, 40], layercol=5)

# ---------- 5. Fields ----------
rows = [[f["page_id"], PAGEBYID.get(f["page_id"], {}).get("page_name", ""), f["field_name"], f["label"],
         f["source_entity"], f["source_attribute"], f["field_type"], f["required_flag"],
         f["lov_source_type"], f["lov_source_ref"], f["sensitivity_class"], f["notes"]] for f in FIELDS]
sheet("Fields",
      ["Page ID", "Screen", "Field", "Label", "Source entity", "Source attribute", "Type", "Req?",
       "LOV source", "LOV ref", "Sensitivity", "Notes"],
      rows, [10, 26, 18, 20, 24, 22, 10, 7, 11, 26, 13, 34])

# ---------- 6. OIC / BIP jobs -> ATP tables (from technical doc) ----------
wb_t = openpyxl.load_workbook(TECH, read_only=True, data_only=True)
ws_o = wb_t["OIC-ATP-Tables"]
orows = [[s(c) for c in r] for r in ws_o.iter_rows(values_only=True)]
ohi = next(i for i, r in enumerate(orows) if r and r[0] == "S.No")
ohdr = orows[ohi]
jrows = []
for r in orows[ohi + 1:]:
    if any(r) and (len(r) > 1 and r[1]):
        jrows.append([r[1], r[2] if len(r) > 2 else "", r[4] if len(r) > 4 else "",
                      r[5] if len(r) > 5 else "", r[6] if len(r) > 6 else ""])
sheet("OIC-BIP jobs",
      ["OIC integration", "Scheduled?", "BI Publisher report (.xdo)", "ATP table(s) loaded (RITE_PDSC_*)", "Fusion source REST"],
      jrows, [34, 16, 50, 44, 40])

# ---------- 7. Full REST endpoints (from technical doc) ----------
ws_v = wb_t["VBCS-FieldName-API"]
vrows = [[s(c) for c in r] for r in ws_v.iter_rows(values_only=True)]
vhi = next(i for i, r in enumerate(vrows) if r and r[0] == "S.No")


def lyr(u):
    if "ords/pdsc" in u:
        return "ORDS"
    if "fscmRestApi" in u:
        return "Fusion REST"
    if "integration" in u and "oraclecloud" in u:
        return "OIC"
    return ""


erows = []; cur = ""
for r in vrows[vhi + 1:]:
    rr = (r + [""] * 7)[:7]
    screen, field, ords, fus = rr[1], rr[2], " ".join(rr[3].split()), " ".join(rr[6].split())
    if screen:
        cur = screen
    if not (field or ords or fus):
        continue
    erows.append([cur, field or "(see action above)", lyr(ords), ords, fus])
sheet("REST endpoints",
      ["Screen", "Field / Action", "Layer", "Endpoint URL (actual call)", "Underlying Fusion REST (source)"],
      erows, [26, 38, 13, 68, 66], layercol=2)

# ---------- 8. Rules ----------
rows = [[r["rule_id"], r["rule_name"], r["rule_category"], r["rule_scope"], r["rule_expression"],
         r["error_message"], r["severity"]] for r in RULES]
sheet("Rules", ["Rule", "Name", "Category", "Scope", "Expression", "Error message", "Severity"],
      rows, [10, 34, 11, 30, 44, 40, 11])

# ---------- 9. Personas ----------
rows = [[p["persona_id"], p["persona_name"], p["business_role"], p["app_role_code"],
         p["fusion_role_dependency"], p["access_scope"], p["notes"]] for p in PERS]
sheet("Personas", ["Persona", "Name", "Business role", "App role code", "Fusion role", "Access scope", "Notes"],
      rows, [10, 28, 30, 30, 30, 18, 44])

out.save(OUT)
print("SAVED:", OUT)
print("sheets:", out.sheetnames)
print("pages=%d ints=%d acts=%d fields=%d rules=%d personas=%d jobs=%d endpoints=%d" % (
    len(PAGES), len(INTS), len(ACTS), len(FIELDS), len(RULES), len(PERS), len(jrows), len(erows)))
