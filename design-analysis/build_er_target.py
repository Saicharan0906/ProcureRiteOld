# -*- coding: utf-8 -*-
"""Target-state ER for the NEW ProcureRite (Redwood, direct Fusion REST).
Principle: call Oracle Fusion REST directly -> no OIC+BIP+ORDS caching for
master/reference/Oracle-document data. Keep ATP tables ONLY for ProcureRite-owned
data (plan, expedite, config), now with PROPER primary & foreign keys."""

OUT = r"C:/Users/SaicharanVadlakonda/Downloads/ProcureRite_ER_Target_Design.html"

# ---- KEPT tables (ProcureRite-owned) with proposed clean schema + real keys ----
# (entity, [(col, type, key, comment)]) ; key in {PK, FK, ""}
KEEP = [
    ("PR_PLAN_LINE", [
        ("plan_line_id", "number", "PK", "surrogate key (NEW - replaces no-PK table)"),
        ("project_id", "number", "FK", "-> Fusion project (id only, fetched live)"),
        ("task_id", "number", "FK", "-> Fusion task (id only, fetched live)"),
        ("item_id", "number", "FK", "-> Fusion item (id only)"),
        ("supplier_id", "number", "FK", "-> Fusion supplier (id only)"),
        ("planned_qty", "number", "", ""),
        ("planned_cost", "number", "", ""),
        ("need_by_date", "date", "", ""),
        ("status", "string", "", "Draft / Ready for Procurement"),
    ]),
    ("PR_PLAN_LINE_AUDIT", [
        ("audit_id", "number", "PK", ""),
        ("plan_line_id", "number", "FK", "-> PR_PLAN_LINE"),
        ("changed_attr", "string", "", ""),
        ("old_value", "string", "", ""),
        ("new_value", "string", "", ""),
        ("changed_by", "string", "", ""),
        ("changed_on", "datetime", "", ""),
    ]),
    ("PR_EXECUTION", [
        ("execution_id", "number", "PK", ""),
        ("plan_line_id", "number", "FK", "-> PR_PLAN_LINE"),
        ("requisition_number", "string", "", "Fusion ref only (no local copy)"),
        ("po_header_id", "number", "", "Fusion ref only"),
        ("negotiation_id", "number", "", "Fusion ref only"),
        ("receipt_number", "string", "", "Fusion ref only"),
    ]),
    ("PR_EXPEDITE", [
        ("expedite_id", "number", "PK", ""),
        ("execution_id", "number", "FK", "-> PR_EXECUTION"),
        ("po_header_id", "number", "", "Fusion ref"),
        ("required_at_site_date", "date", "", ""),
        ("promised_date", "date", "", ""),
        ("hold_status", "string", "", "set via Fusion PO action live"),
    ]),
    ("PR_EXPEDITE_COMMUNICATION", [
        ("comm_id", "number", "PK", ""),
        ("expedite_id", "number", "FK", "-> PR_EXPEDITE"),
        ("method", "string", "", "Email / Note"),
        ("to_address", "string", "", ""),
        ("subject", "string", "", ""),
        ("body", "clob", "", ""),
    ]),
    ("PR_EXPEDITE_DOCUMENT", [
        ("doc_id", "number", "PK", ""),
        ("expedite_id", "number", "FK", "-> PR_EXPEDITE"),
        ("file_name", "string", "", ""),
        ("file_ref", "string", "", "stored in object store / Fusion attach"),
    ]),
    ("PR_PO_ACTIVITY", [
        ("activity_id", "number", "PK", ""),
        ("expedite_id", "number", "FK", "-> PR_EXPEDITE"),
        ("po_header_id", "number", "", "Fusion ref"),
        ("activity", "string", "", "Required At Site / Inspection ..."),
        ("assignee", "string", "", ""),
        ("planned_date", "date", "", ""),
        ("actual_date", "date", "", ""),
        ("status", "string", "", "Assigned / WIP / Complete"),
    ]),
    ("PR_APP_CONFIG", [
        ("business_unit_id", "number", "PK", ""),
        ("defaults_json", "clob", "", "PR/PO/Receipt/RFQ defaults"),
        ("flags_json", "clob", "", "feature toggles, Oracle deep-link"),
    ]),
]

RELS = [
    ("PR_PLAN_LINE", "PR_PLAN_LINE_AUDIT", "||--o{", "plan_line_id"),
    ("PR_PLAN_LINE", "PR_EXECUTION", "||--o|", "plan_line_id"),
    ("PR_EXECUTION", "PR_EXPEDITE", "||--o{", "execution_id"),
    ("PR_EXPEDITE", "PR_EXPEDITE_COMMUNICATION", "||--o{", "expedite_id"),
    ("PR_EXPEDITE", "PR_EXPEDITE_DOCUMENT", "||--o{", "expedite_id"),
    ("PR_EXPEDITE", "PR_PO_ACTIVITY", "||--o{", "expedite_id"),
]

# ---- decisions for EVERY current table ----
# (current_table, decision, replacement / target, why)
DROP_REST = "DROP - call Fusion REST directly"
DROP_VIEW = "DROP table - make a DB view / live join"
KEEP_TAG = "KEEP (app-owned)"
CACHE = "OPTIONAL thin cache (perf only)"

DECISIONS = [
    # current name, decision, replacement, rationale, group
    ("RITE_PDSC_PLAN_DETAILS", KEEP_TAG, "PR_PLAN_LINE (+ PK)", "ProcureRite's own data; add surrogate PK & FKs.", "Keep"),
    ("RITE_PDSC_PLAN_DETAILS_AUDIT", KEEP_TAG, "PR_PLAN_LINE_AUDIT", "Audit trail must persist locally.", "Keep"),
    ("RITE_PDSC_EXECUTE_DETAILS", KEEP_TAG, "PR_EXECUTION (refs only)", "Keep the link plan-line->Oracle docs, but store only Oracle keys, not copies.", "Keep"),
    ("RITE_PDSC_EXPEDITE_WORKBENCH", KEEP_TAG, "PR_EXPEDITE", "Expediting state is app-owned.", "Keep"),
    ("RITE_PDSC_COMMUNICATION_LOG", KEEP_TAG, "PR_EXPEDITE_COMMUNICATION", "Supplier comms history is app-owned.", "Keep"),
    ("RITE_PDSC_EXPEDITE_DOCUMENTS", KEEP_TAG, "PR_EXPEDITE_DOCUMENT", "Doc metadata app-owned; file in object store / Fusion attach.", "Keep"),
    ("RITE_PDSC_PO_ADDITIONAL_ACTIONS", KEEP_TAG, "PR_PO_ACTIVITY", "PO Activities are app-owned.", "Keep"),
    ("RITE_PDSC_APPLICATION_MAINTENANCE", KEEP_TAG, "PR_APP_CONFIG", "Admin config app-owned.", "Keep"),

    ("RITE_PDSC_ORACLE_REQ_DETAILS", DROP_REST, "GET fscmRestApi/purchaseRequisitions", "Oracle Req view reads Fusion live - no OIC sync, no copy. Store just requisition_number on PR_EXECUTION.", "Drop - Oracle docs"),
    ("RITE_PDSC_ORACLE_PO_DETAILS", DROP_REST, "GET fscmRestApi/purchaseOrders", "Oracle PO view reads Fusion live.", "Drop - Oracle docs"),
    ("RITE_PDSC_ORACLE_REC_DETAILS", DROP_REST, "GET fscmRestApi/receivingReceiptRequests", "Receipt view reads Fusion live.", "Drop - Oracle docs"),
    ("RITE_PDSC_PREP_REQ_DETAILS", DROP_REST, "GET fscmRestApi/requisitionPreparers", "Preparer/requester fetched live during execution.", "Drop - Oracle docs"),
    ("RITE_PDSC_MATERIAL_ALLOCATION", DROP_REST, "GET fscmRestApi/purchaseOrders + receipts", "Receiving allocation joined live from PO/receipt REST.", "Drop - Oracle docs"),

    ("RITE_PDSC_PJF_PROJECTS_ALL", DROP_REST, "GET fscmRestApi/projects (q= search)", "Project LOV via direct REST type-ahead - never pull all rows.", "Drop - master/LOV"),
    ("RITE_PDSC_PROJECT_DETAILS", DROP_REST, "GET fscmRestApi/projects/{id}", "Project header fetched live on select.", "Drop - master/LOV"),
    ("RITE_PDSC_PROJ_TASKS", DROP_REST, "GET fscmRestApi/.../projectTasks (q=)", "Task LOV via REST scoped to selected project.", "Drop - master/LOV"),
    ("RITE_PDSC_TASK_DETAILS", DROP_REST, "GET projectTasks", "Same as above; remove duplicate task table.", "Drop - master/LOV"),
    ("RITE_PDSC_SUPPLIER_DETAILS", DROP_REST, "GET fscmRestApi/suppliers (q=)", "Supplier LOV via REST type-ahead.", "Drop - master/LOV"),
    ("RITE_PDSC_APPROVED_SUPPLIERS", DROP_REST, "GET fscmRestApi/approvedSupplierListEntries", "Approved suppliers via REST.", "Drop - master/LOV"),
    ("RITE_PDSC_BUYER_DETAILS", DROP_REST, "GET fscmRestApi/buyersLOV", "Already direct-REST capable.", "Drop - master/LOV"),
    ("RITE_PDSC_EGP_ITEMS", CACHE, "GET fscmRestApi/itemsV2 (q=) - or thin cache", "30k rows: use REST type-ahead; cache only if search latency is bad.", "Drop - master/LOV"),
    ("RITE_PDSC_EGP_ITEM_CAT", CACHE, "itemsV2 expand=ItemCategory - or thin cache", "118k rows: prefer REST scoped to item; cache only if needed.", "Drop - master/LOV"),
    ("RITE_PDSC_EXP_TYPES", DROP_REST, "GET fscmRestApi/expenditureTypesLOV", "Direct REST LOV.", "Drop - master/LOV"),
    ("RITE_PDSC_INV_ORG", DROP_REST, "GET fscmRestApi/inventoryOrganizationsLOV", "Direct REST LOV.", "Drop - master/LOV"),
    ("RITE_PDSC_FUN_BU_DETAILS", DROP_REST, "GET fscmRestApi/.../businessUnitsLOV", "Direct REST LOV.", "Drop - master/LOV"),
    ("RITE_PDSC_CURRENCY_CODE", DROP_REST, "GET fscmRestApi/currenciesLOV", "Direct REST LOV.", "Drop - master/LOV"),
    ("RITE_PDSC_UNITS_OF_MEASURE", DROP_REST, "GET fscmRestApi/unitsOfMeasure", "Direct REST LOV.", "Drop - master/LOV"),
    ("RITE_PDSC_ITEM_ONHAND", DROP_REST, "GET fscmRestApi/itemQuantitiesOnHand", "On-hand live from Inventory REST.", "Drop - master/LOV"),
    ("RITE_PDSC_NEGOTIATION_TEMPLATES", DROP_REST, "GET fscmRestApi/supplierNegotiationTemplates", "Templates via REST.", "Drop - master/LOV"),

    ("RITE_PDSC_COST_TRACKER", DROP_VIEW, "view over PR_PLAN_LINE + live PO REST", "Compute planned-vs-actual on the fly (or a reporting view) instead of a stored table.", "Drop - derived"),
    ("RITE_PDSC_DELIVERY_TRACKER", DROP_VIEW, "view over PR_EXECUTION + live PO REST", "Delivery dates come live from PO schedules.", "Drop - derived"),
]

# ----- build mermaid -----
lines = ["erDiagram"]
for ent, cols in KEEP:
    lines.append("  %s {" % ent)
    for i, (c, t, k, cm) in enumerate(cols):
        note = ' "%s"' % cm if cm else ""
        lines.append("    %s %s %s%s" % (t, c, k, note))
    lines.append("  }")
for a, b, card, lab in RELS:
    lines.append('  %s %s %s : "%s"' % (a, card, b, lab))
mmd = "\n".join(lines)
open("ProcureRite_ER_Target.mmd", "w", encoding="utf-8").write(mmd)

# ----- guide -----
GROUPS = ["Keep", "Drop - Oracle docs", "Drop - master/LOV", "Drop - derived"]
DECLR = {KEEP_TAG: "keep", DROP_REST: "drop", DROP_VIEW: "view", CACHE: "cache"}
guide = []
n_keep = sum(1 for d in DECISIONS if d[1] == KEEP_TAG)
n_drop = sum(1 for d in DECISIONS if d[1] in (DROP_REST, DROP_VIEW))
n_cache = sum(1 for d in DECISIONS if d[1] == CACHE)
for g in GROUPS:
    rowshtml = ""
    for cur, dec, repl, why, grp in DECISIONS:
        if grp != g:
            continue
        cls = DECLR.get(dec, "")
        rowshtml += ('<tr><td class="tn">%s</td><td><span class="dec %s">%s</span></td>'
                     '<td class="rep">%s</td><td>%s</td></tr>') % (cur, cls, dec, repl, why)
    if rowshtml:
        guide.append('<h3>%s</h3><table><tr><th>Current table</th><th>Decision</th>'
                     '<th>New design / replacement</th><th>Why</th></tr>%s</table>' % (g, rowshtml))

html = """<!doctype html><html><head><meta charset="utf-8">
<title>ProcureRite - TARGET ER (direct Fusion REST)</title>
<script src="https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.min.js"></script>
<style>
 body{font-family:Segoe UI,Arial,sans-serif;margin:0;background:#f2f5f6;color:#26323c}
 header{background:#2E4D4F;color:#fff;padding:12px 18px}
 header h1{margin:0;font-size:18px} header p{margin:5px 0 0;font-size:12.5px;color:#d7e3e5;max-width:1100px}
 #bar{padding:8px 18px;background:#fff;border-bottom:1px solid #d9dee3}
 button{background:#2E4D4F;color:#fff;border:0;border-radius:5px;padding:6px 12px;margin-right:6px;cursor:pointer}
 #wrap{overflow:auto;max-height:60vh;border-bottom:2px solid #2E4D4F}
 #dia{transform-origin:0 0;padding:18px}
 .note{font-size:12px;color:#55626d}
 #guide{padding:14px 22px} #guide h2{color:#2E4D4F;margin-bottom:4px}
 .sum{font-size:13px;background:#fff;border:1px solid #d9dee3;border-radius:6px;padding:10px 12px;margin-bottom:8px}
 #guide h3{color:#2E4D4F;margin:16px 0 4px;border-left:4px solid #2E4D4F;padding-left:8px}
 #guide table{border-collapse:collapse;width:100%;font-size:12.5px;margin-bottom:6px}
 #guide th{background:#2E4D4F;color:#fff;text-align:left;padding:5px 8px}
 #guide td{border:1px solid #d9dee3;padding:5px 8px;vertical-align:top}
 #guide td.tn{font-family:Consolas,monospace;font-weight:bold;white-space:nowrap}
 #guide td.rep{font-family:Consolas,monospace;color:#15683A}
 .dec{display:inline-block;color:#fff;font-weight:bold;font-size:11px;border-radius:4px;padding:1px 6px;white-space:nowrap}
 .dec.keep{background:#15683A} .dec.drop{background:#A33A3A} .dec.view{background:#1A4F8A} .dec.cache{background:#9A5200}
</style></head><body>
<header><h1>ProcureRite &mdash; TARGET ER design (call Oracle Fusion REST directly)</h1>
<p>New principle: the Redwood UI calls <b>Oracle Fusion REST directly</b> for all master/reference data and Oracle documents &mdash;
so the OIC + BI&nbsp;Publisher + ORDS caching layer is <b>removed</b>. ProcureRite keeps ATP tables <b>only for data it owns</b>
(plan, execution links, expediting, config), now with proper PRIMARY and FOREIGN keys. Below: the lean app schema, then the table-by-table decision.</p></header>
<div id="bar">
 <button onclick="z(0.1)">Zoom +</button><button onclick="z(-0.1)">Zoom &minus;</button><button onclick="r()">Reset</button>
 <span class="note">Top: the new app-owned schema (8 tables, real keys). Scroll down: keep/drop decision for all 30 current tables.</span>
</div>
<div id="wrap"><div id="dia"><pre class="mermaid">
__MMD__
</pre></div></div>
<section id="guide">
 <h2>What to change &mdash; table by table</h2>
 <div class="sum"><b>Net effect:</b> keep <b>__KEEP__</b> app-owned tables (with new PK/FK), drop <b>__DROP__</b> cache/sync tables (replaced by direct REST or DB views), and <b>__CACHE__</b> only-if-needed thin caches for very large LOVs.
 &nbsp; <span class="dec keep">KEEP</span> app data &nbsp; <span class="dec drop">DROP</span> call REST live &nbsp; <span class="dec view">VIEW</span> compute/derive &nbsp; <span class="dec cache">CACHE</span> perf only.</div>
 __GUIDE__
 <h3>Also do (design hygiene)</h3>
 <table><tr><th>Change</th><th>Why</th></tr>
 <tr><td>Add real PRIMARY KEYs to the kept tables</td><td>Today PLAN/EXECUTE/EXPEDITE have NO primary key - add surrogate IDs.</td></tr>
 <tr><td>Add real FOREIGN KEYs between kept tables</td><td>The DB has 0 FKs today; enforce plan-&gt;execution-&gt;expedite-&gt;children integrity.</td></tr>
 <tr><td>Store only Oracle KEYS (requisition_number, po_header_id, receipt_number)</td><td>Don't copy Oracle rows; fetch details live via REST when a screen opens.</td></tr>
 <tr><td>Use server-side search (q= / smart-search) for big LOVs</td><td>itemsV2 (30k) / categories (118k) / tasks (92k): never load all; type-ahead REST.</td></tr>
 <tr><td>Drop the OIC 'Refresh ERP' + BIP populate jobs</td><td>No longer needed once views read Fusion REST live (removes staleness & a whole moving part).</td></tr>
 <tr><td>For dashboards needing cross-PO aggregation, use a reporting view/BI</td><td>If direct REST aggregation is too slow, use an analytics view rather than per-screen ATP copies.</td></tr>
 </table>
</section>
<section id="perf">
 <h2>Performance strategy &mdash; don't drop ALL caching</h2>
 <div class="sum"><b>The trade-off:</b> direct Fusion REST is <b>always live</b>, but it has <b>per-call latency</b>, returns <b>paginated</b> rows, is <b>rate-limited</b>, and <b>cannot join or aggregate</b> across resources.
 So eliminate caching where a <b>live fetch-by-key</b> is fast; <b>keep a targeted cache / analytics layer</b> where scale or aggregation demands it. Tier the data:</div>
 <table><tr><th>Tier</th><th>Data</th><th>Approach in the new design</th><th>Why</th></tr>
 <tr><td><b>A - by key</b></td><td>PO / Req / Receipt detail, item-by-id; opening a drill-back screen</td><td>Direct Fusion REST, fetch by key (q=POHeaderId=...)</td><td>One fast call, always live. No table needed.</td></tr>
 <tr><td><b>B - small LOV</b></td><td>Currency(267), UOM(117), Exp types(246), Inv org(333), BU, Buyers(195), Line types</td><td>Fetch once, cache in VBCS app/session state; refresh on app load</td><td>Tiny & rarely change - cache in the browser, not in ATP.</td></tr>
 <tr><td><b>C - huge LOV</b></td><td>Items(30k), Item categories(118k), Tasks(92k), Suppliers(5k)</td><td>Server-side type-ahead only: min 2-3 chars, debounce ~300ms, q= filter, limit 25. Thin nightly read-cache ONLY if REST search latency is unacceptable</td><td>Never pull all rows. This is the one place a small cache may still earn its keep.</td></tr>
 <tr><td><b>D - dashboards</b></td><td>Cost Tracker, Delivery Tracker (planned vs actual across many POs/lines)</td><td>Aggregate in YOUR ATP (you own plan + execution keys) joined to a refreshed PO-cost/dates snapshot, or OTBI/BI analytics</td><td>REST can't join/aggregate; per-row REST = N+1 calls. Aggregation belongs in SQL/BI.</td></tr>
 <tr><td><b>E - transactions</b></td><td>Create PR / PO / RFQ / Receipt, Hold/Release</td><td>Direct Fusion REST (must be live); idempotency keys; async + poll for slow ones (PO submit 30s)</td><td>Writes must hit Oracle live; protect against double-submit & timeouts.</td></tr>
 </table>
 <h3>Tuning checklist</h3>
 <table><tr><th>Where</th><th>Do</th></tr>
 <tr><td>Every Fusion REST call</td><td>Always send <code>q=</code> filter + <code>limit</code> + <code>fields=</code> + <code>onlyData=true</code>; use <code>expand</code> sparingly; reuse the OAuth token.</td></tr>
 <tr><td>VBCS grids</td><td>ServiceDataProvider with server-side paging (fetchFirst / iterationLimit); never bind a full array; show a paged table, not all rows.</td></tr>
 <tr><td>Smart-search / LOVs</td><td>Debounce input; cache LOV data providers for the session; min characters before firing.</td></tr>
 <tr><td>The 8 app tables</td><td>Index every FK column (plan_line_id, execution_id, expedite_id) so plan-&gt;execute-&gt;expedite joins are fast.</td></tr>
 <tr><td>Avoid N+1</td><td>Fetch the list once; fetch each detail by key only when the user opens it (lazy), not up-front for every row.</td></tr>
 <tr><td>Concurrency</td><td>~40 concurrent users (NFR): cache small LOVs client-side to cut Fusion calls; watch Fusion REST rate limits.</td></tr>
 </table>
 <div class="sum"><b>Net:</b> the new design is usually <b>faster for detail/transactions</b> (one live call vs sync-then-read) and removes stale data, but you must <b>keep server-side search for big LOVs and a SQL/BI layer for dashboards</b> - otherwise direct REST will feel slower than today's cache for those two cases.</div>
</section>
<script>
 mermaid.initialize({startOnLoad:true, er:{useMaxWidth:false}});
 let s=1; const d=document.getElementById('dia');
 function z(x){s=Math.max(0.3,s+x); d.style.transform='scale('+s+')';}
 function r(){s=1; d.style.transform='scale(1)';}
</script></body></html>"""
html = html.replace("__GUIDE__", "\n".join(guide)).replace("__KEEP__", str(n_keep))
html = html.replace("__DROP__", str(n_drop)).replace("__CACHE__", str(n_cache)).replace("__MMD__", mmd)
open(OUT, "w", encoding="utf-8").write(html)
print("SAVED:", OUT)
print("keep=%d drop=%d cache=%d total=%d" % (n_keep, n_drop, n_cache, len(DECISIONS)))
