# -*- coding: utf-8 -*-
"""Before/after side-by-side architecture diagram for the ProcureRite redesign."""

OUT = r"C:/Users/SaicharanVadlakonda/Downloads/ProcureRite_Before_After.html"

BEFORE = """flowchart TB
  subgraph FUS[Oracle Fusion ERP]
    FA["Projects | Items | Suppliers<br/>Requisitions | POs | Receipts"]
  end
  FA -->|extract| BIP["BI Publisher reports (.xdo)"]
  BIP --> OIC["OIC integrations<br/>(populate jobs + Refresh ERP sync)"]
  OIC --> ATP[("ATP database<br/>~30 RITE_PDSC_* tables<br/>cache + app data, NO keys")]
  ATP --> ORDS["ORDS PDSC REST<br/>~68 endpoints"]
  ORDS --> UI["Redwood / VBCS UI"]
  UI -. only live writes<br/>PR/PO/Receipt .-> FA
  classDef extra fill:#F7ECDD,stroke:#9A5200,color:#26323c;
  classDef db fill:#FDECEC,stroke:#A33A3A,color:#26323c;
  class BIP,OIC extra;
  class ATP db;
"""

AFTER = """flowchart TB
  subgraph FUS[Oracle Fusion ERP]
    FA["Projects | Items | Suppliers<br/>Requisitions | POs | Receipts"]
  end
  UI["Redwood / VBCS UI"] -->|"LOVs, master data &<br/>Oracle docs &mdash; LIVE (q= search)"| FA
  FA -->|"create PR/PO/RFQ/Receipt, Hold"| UI
  UI -->|"app-owned data only"| ORDS["ORDS PDSC REST (lean)"]
  ORDS --> ATP[("ATP database<br/>8 PR_* tables<br/>with PK + FK")]
  GONE["REMOVED: BI Publisher + OIC<br/>populate/sync layer"]
  classDef good fill:#E3F1E8,stroke:#15683A,color:#26323c;
  classDef gone fill:#F2F2F2,stroke:#9aa3ab,color:#9aa3ab,stroke-dasharray:5 4;
  class ATP,ORDS good;
  class GONE gone;
"""

COMPARE = [
    ("Data access for master/LOV & Oracle docs", "Fusion -> BIP -> OIC -> ATP -> ORDS -> UI", "UI -> Fusion REST directly"),
    ("Moving parts", "BI Publisher reports + OIC flows + ORDS + ATP cache", "Fusion REST + a lean ORDS for app data"),
    ("ATP tables to maintain", "~30 (RITE_PDSC_*)", "8 (PR_*) app-owned only"),
    ("Primary / foreign keys", "0 FKs, many tables have no PK", "Proper PK + FK on every kept table"),
    ("Data freshness", "Stale until a populate job / 'Refresh ERP' runs", "Always live (no Sync button needed)"),
    ("Failure points", "Sync job fails -> stale / missing data", "Fewer hops -> fewer failures"),
    ("Big LOVs (items 30k, cats 118k, tasks 92k)", "Whole list copied into ATP", "Server-side type-ahead (q=) - or thin cache only if slow"),
    ("Dashboards (cost/delivery)", "Stored RITE_PDSC_*_TRACKER tables", "DB view / live compute (or BI for heavy aggregation)"),
    ("What ProcureRite stores", "Fusion copies + its own data (mixed)", "Only its own data: plan, execution links, expedite, config"),
]

rows = "".join(
    '<tr><td class="dim">%s</td><td class="b">%s</td><td class="a">%s</td></tr>' % (d, b, a)
    for d, b, a in COMPARE)

html = """<!doctype html><html><head><meta charset="utf-8">
<title>ProcureRite - Before vs After architecture</title>
<script src="https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.min.js"></script>
<style>
 body{font-family:Segoe UI,Arial,sans-serif;margin:0;background:#f2f5f6;color:#26323c}
 header{background:#2E4D4F;color:#fff;padding:12px 18px}
 header h1{margin:0;font-size:18px} header p{margin:5px 0 0;font-size:12.5px;color:#d7e3e5;max-width:1150px}
 .grid{display:grid;grid-template-columns:1fr 1fr;gap:0}
 .col{padding:14px 18px}
 .col.before{background:#fbf4ea;border-right:3px solid #2E4D4F}
 .col.after{background:#eef6f0}
 .col h2{margin:0 0 8px;font-size:16px}
 .before h2{color:#9A5200} .after h2{color:#15683A}
 .tag{display:inline-block;color:#fff;font-size:11px;font-weight:bold;border-radius:4px;padding:2px 8px;margin-left:6px}
 .tag.b{background:#9A5200} .tag.a{background:#15683A}
 .mermaid{background:transparent}
 section{padding:14px 22px}
 h3{color:#2E4D4F;border-left:4px solid #2E4D4F;padding-left:8px}
 table{border-collapse:collapse;width:100%;font-size:13px;background:#fff}
 th{background:#2E4D4F;color:#fff;text-align:left;padding:7px 9px}
 td{border:1px solid #d9dee3;padding:7px 9px;vertical-align:top}
 td.dim{font-weight:bold;width:24%}
 td.b{background:#fbf4ea;width:38%} td.a{background:#eef6f0;width:38%;color:#15683A}
 .note{font-size:12px;color:#55626d;padding:0 22px 14px}
</style></head><body>
<header><h1>ProcureRite &mdash; architecture redesign: Before vs After</h1>
<p>Today every master/reference list and every Oracle document is copied into ATP by BI&nbsp;Publisher + OIC and served by ORDS.
In the new Redwood design the UI calls <b>Oracle Fusion REST directly</b>, so that whole caching layer is removed and ProcureRite keeps
only the 8 tables it actually owns.</p></header>

<div class="grid">
 <div class="col before"><h2>BEFORE &mdash; current (cache everything) <span class="tag b">OIC + BIP + ORDS</span></h2>
  <pre class="mermaid">__BEFORE__</pre></div>
 <div class="col after"><h2>AFTER &mdash; new design (call REST directly) <span class="tag a">Direct Fusion REST</span></h2>
  <pre class="mermaid">__AFTER__</pre></div>
</div>

<section>
 <h3>Side-by-side comparison</h3>
 <table><tr><th>Dimension</th><th>BEFORE (current)</th><th>AFTER (new design)</th></tr>__ROWS__</table>
</section>
<p class="note">Bottom line: ~30 ATP tables &rarr; 8; remove the BIP + OIC populate/sync layer; data is always live; add real PK/FK.
Keep a thin cache only for very large LOVs if server-side search latency is unacceptable.</p>

<script>mermaid.initialize({startOnLoad:true, flowchart:{useMaxWidth:true}});</script>
</body></html>"""
html = (html.replace("__BEFORE__", BEFORE).replace("__AFTER__", AFTER).replace("__ROWS__", rows))
open(OUT, "w", encoding="utf-8").write(html)
print("SAVED:", OUT)
