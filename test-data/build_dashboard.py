#!/usr/bin/env python3
"""
Build the ProcureRite issue/fix DASHBOARD.

Reads test-data/issues.json (the tracker) + the latest UI test result
(_ui_out/results_*.json, if present) and writes a self-contained
test-data/dashboard.html — open it in any browser (data is embedded inline, so
no server/CORS needed). Re-run after editing issues.json.

  python build_dashboard.py

To LOG a new issue: append an object to issues.json "issues" (id, date, area,
issue, cause, fix, status [Fixed|Open|InProgress|KnownLimitation], commit) and
re-run this. There's also a helper:  python build_dashboard.py --add
"""
import os
import re
import sys
import json
import glob
import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
ISSUES = os.path.join(HERE, "issues.json")
OUT = os.path.join(HERE, "dashboard.html")
RESULTS_DIR = os.path.join(HERE, "_ui_out")


def latest_ui_results():
    files = sorted(glob.glob(os.path.join(RESULTS_DIR, "results_*.json")))
    if not files:
        return None
    try:
        return {"file": os.path.basename(files[-1]), "rows": json.load(open(files[-1], encoding="utf-8"))}
    except Exception:
        return None


def add_interactive(data):
    print("Add an issue to the tracker (blank id to cancel):")
    iid = input("  id (e.g. PR-029): ").strip()
    if not iid:
        print("cancelled"); return
    obj = {
        "id": iid,
        "date": datetime.date.today().isoformat(),
        "area": input("  area: ").strip(),
        "issue": input("  issue: ").strip(),
        "cause": input("  cause: ").strip(),
        "fix": input("  fix: ").strip(),
        "status": (input("  status [Fixed/Open/InProgress/KnownLimitation] (Fixed): ").strip() or "Fixed"),
        "commit": input("  commit: ").strip(),
    }
    data["issues"].append(obj)
    json.dump(data, open(ISSUES, "w", encoding="utf-8"), indent=2)
    print("added " + iid + " to issues.json")


HTML = """<!doctype html><html><head><meta charset="utf-8"><title>ProcureRite — Issue & Fix Dashboard</title>
<style>
:root{--teal:#1f4e4a;--bg:#f4f6f7;--card:#fff;--line:#e2e6e9;--muted:#5a6b7b}
*{box-sizing:border-box} body{margin:0;font-family:Segoe UI,Roboto,Helvetica,Arial,sans-serif;background:var(--bg);color:#1a2b33}
header{background:var(--teal);color:#fff;padding:18px 26px} header h1{margin:0;font-size:20px} header .sub{opacity:.8;font-size:13px;margin-top:4px}
.wrap{padding:20px 26px;max-width:1500px;margin:0 auto}
.cards{display:flex;gap:14px;flex-wrap:wrap;margin-bottom:18px}
.kpi{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:14px 18px;min-width:130px;box-shadow:0 1px 4px rgba(0,0,0,.05)}
.kpi .n{font-size:26px;font-weight:700} .kpi .l{font-size:12px;color:var(--muted);text-transform:uppercase;letter-spacing:.04em}
.kpi.fixed .n{color:#15683a} .kpi.open .n{color:#b3261e} .kpi.prog .n{color:#8a5300} .kpi.known .n{color:#1a4f8a}
.bar{display:flex;gap:10px;align-items:center;flex-wrap:wrap;margin-bottom:12px}
.bar input{flex:1;min-width:220px;padding:9px 12px;border:1px solid var(--line);border-radius:8px;font-size:14px}
.chip{border:1px solid var(--line);background:#fff;border-radius:16px;padding:5px 12px;font-size:12px;cursor:pointer;user-select:none}
.chip.on{background:var(--teal);color:#fff;border-color:var(--teal)}
table{width:100%;border-collapse:collapse;background:var(--card);border:1px solid var(--line);border-radius:10px;overflow:hidden}
th,td{padding:10px 12px;text-align:left;font-size:13px;border-bottom:1px solid var(--line);vertical-align:top}
th{background:#eef2f3;font-weight:600;position:sticky;top:0}
tr:hover td{background:#fafcfc}
.pill{display:inline-block;padding:2px 9px;border-radius:11px;font-size:11px;font-weight:600;white-space:nowrap}
.s-Fixed{background:#e3f3e6;color:#15683a}.s-Open{background:#fde7e7;color:#b3261e}.s-InProgress{background:#fdecd2;color:#8a5300}.s-KnownLimitation{background:#e3eefc;color:#1a4f8a}
.s-REST{background:#e3f3e6;color:#15683a}.s-Hybrid{background:#e3eefc;color:#1a4f8a}.s-ORDS{background:#eceef0;color:#5a6b7b}.s-Blocked{background:#fde7e7;color:#b3261e}
.s-Keep{background:#e3f3e6;color:#15683a}.s-Drop{background:#fde7e7;color:#b3261e}.s-View{background:#e3eefc;color:#1a4f8a}.s-Cache{background:#fdecd2;color:#8a5300}.s-Sync{background:#f3e8fd;color:#6b21a8}
.area{color:var(--muted);font-weight:600;white-space:nowrap}
.cm{font-family:Consolas,monospace;font-size:11px;color:var(--muted)}
.uirow td{font-size:12px}
h2{font-size:15px;margin:24px 0 8px}
.muted{color:var(--muted);font-size:12px}
.tabs{display:flex;gap:4px;margin-bottom:16px;border-bottom:2px solid var(--line)}
.tab{padding:10px 18px;cursor:pointer;font-size:14px;font-weight:600;color:var(--muted);border-bottom:3px solid transparent;margin-bottom:-2px}
.tab.on{color:var(--teal);border-bottom-color:var(--teal)}
.pane{display:none}.pane.on{display:block}
.mono{font-family:Consolas,monospace;font-size:12px}
.arrow{color:var(--teal);font-weight:700}
</style></head><body>
<header><h1>ProcureRite — Issue &amp; Fix Dashboard</h1><div class="sub">__PROJECT__ · generated __WHEN__ · __UICOUNT__</div></header>
<div class="wrap">
  <div class="tabs" id="tabs">
    <div class="tab on" data-pane="p-issues">Issues &amp; Fixes</div>
    <div class="tab" data-pane="p-rest">ORDS &rarr; REST</div>
    <div class="tab" data-pane="p-tables">DB Tables (31&rarr;8)</div>
    <div class="tab" data-pane="p-oic">OIC Removal</div>
    <div class="tab" data-pane="p-ui">UI Tests</div>
    <div class="tab" data-pane="p-enh">Enhancements</div>
  </div>

  <div class="pane on" id="p-issues">
    <div class="cards" id="kpis"></div>
    <div class="bar">
      <input id="q" placeholder="Search issue / fix / area / id…" oninput="render()">
      <span id="statusChips"></span>
    </div>
    <table id="tbl"><thead><tr><th>ID</th><th>Date</th><th>Area</th><th>Issue</th><th>Root cause</th><th>Fix</th><th>Status</th><th>Commit</th></tr></thead><tbody id="rows"></tbody></table>
  </div>

  <div class="pane" id="p-rest">
    <div class="cards" id="restkpis"></div>
    <div class="bar">
      <input id="rq" placeholder="Search page / feature / endpoint…" oninput="restRender()">
      <span id="restChips"></span>
    </div>
    <p class="muted" id="restNote"></p>
    <table id="resttbl"><thead><tr><th>Page</th><th>Feature</th><th>Before (ORDS / OIC)</th><th></th><th>After (Fusion REST)</th><th>Status</th><th>Ref</th></tr></thead><tbody id="restrows"></tbody></table>
  </div>

  <div class="pane" id="p-tables">
    <div class="cards" id="tblkpis"></div>
    <div class="bar">
      <input id="tq" placeholder="Search table / replacement / decision…" oninput="tblRender()">
      <span id="tblChips"></span>
    </div>
    <p class="muted" id="tblNote"></p>
    <table id="tbltbl"><thead><tr><th>Current ATP table</th><th>Decision</th><th></th><th>Replaced by / becomes</th><th>Group</th></tr></thead><tbody id="tblrows"></tbody></table>
  </div>

  <div class="pane" id="p-oic">
    <div class="cards" id="oickpis"></div>
    <p class="muted" id="oicNote"></p>
    <h2>Per-screen — direct REST or OIC? &amp; how to remove OIC</h2>
    <div class="bar"><input id="oq" placeholder="Search screen / approach / table…" oninput="oicRender()"><span id="oicChips"></span></div>
    <table id="oictbl"><thead><tr><th>Screen</th><th>Reads</th><th>OIC?</th><th>Approach</th><th>To remove OIC (insert/update)</th><th>Verdict</th></tr></thead><tbody id="oicrows"></tbody></table>
    <h2>Column source map (ERP-fed pages) — which column comes from OIC/ERP vs UI</h2>
    <div class="bar"><input id="ocq" placeholder="Search column / source / field…" oninput="oicColRender()"><span id="oicColChips"></span></div>
    <table id="oicctbl"><thead><tr><th>Page</th><th>Column</th><th>Source</th><th>Comes from</th></tr></thead><tbody id="oiccrows"></tbody></table>
  </div>

  <div class="pane" id="p-ui">
    <h2>Latest UI test run __UIFILE__</h2>
    <table id="uitbl"><thead><tr><th>#</th><th>Category</th><th>Test</th><th>Status</th><th>Issue</th><th>Fix / Diagnosis</th></tr></thead><tbody id="uirows"></tbody></table>
  </div>

  <div class="pane" id="p-enh">
    <h2>Planned enhancements / new features (backlog)</h2>
    <p class="muted">Requested capabilities not built yet — typically blocked on Fusion / dev20 configuration. Match the old app today; revisit when the dependency is in place.</p>
    <table id="enhtbl"><thead><tr><th>ID</th><th>Date</th><th>Area</th><th>Feature</th><th>Old-app behaviour</th><th>Depends on / blocked by</th><th>Status</th></tr></thead><tbody id="enhrows"></tbody></table>
  </div>

  <p class="muted">Tracker source: issues.json · UI results: _ui_out/results_*.json · regenerate with build_dashboard.py</p>
</div>
<script>
var DATA = __DATA__;
var UI = __UI__;
var ALL = DATA.issues || [];
var REST = DATA.rest_migrations || [];
var REDUN = DATA.redundant_tables || [];
var OIC = DATA.oic_analysis || {screens:[],columns:[]};
var ENH = DATA.enhancements || [];
var statusFilter = "";
var restFilter = "";
var tblFilter = "";
var oicVerdictFilter = "";
var oicSrcFilter = "";
function statusList(){ var s={}; ALL.forEach(function(i){s[i.status]=(s[i.status]||0)+1;}); return s; }
function render(){
  var q=(document.getElementById('q').value||'').toLowerCase();
  var rows=document.getElementById('rows'); rows.innerHTML='';
  ALL.filter(function(i){
    if(statusFilter && i.status!==statusFilter) return false;
    if(!q) return true;
    return (i.id+i.area+i.issue+i.cause+i.fix+(i.commit||'')).toLowerCase().indexOf(q)>=0;
  }).forEach(function(i){
    var tr=document.createElement('tr');
    tr.innerHTML='<td><b>'+i.id+'</b></td><td class="muted">'+i.date+'</td><td class="area">'+i.area+'</td><td>'+esc(i.issue)+'</td><td class="muted">'+esc(i.cause)+'</td><td>'+esc(i.fix)+'</td><td><span class="pill s-'+i.status+'">'+i.status+'</span></td><td class="cm">'+(i.commit||'')+'</td>';
    rows.appendChild(tr);
  });
}
function esc(s){ return (s||'').replace(/&/g,'&amp;').replace(/</g,'&lt;'); }
function kpis(){
  var s=statusList(); var total=ALL.length;
  var k=document.getElementById('kpis');
  function card(cls,n,l){ return '<div class="kpi '+cls+'"><div class="n">'+n+'</div><div class="l">'+l+'</div></div>'; }
  k.innerHTML=card('',total,'Total')+card('fixed',s.Fixed||0,'Fixed')+card('open',s.Open||0,'Open')+card('prog',s.InProgress||0,'In&nbsp;Progress')+card('known',s.KnownLimitation||0,'Known&nbsp;Limit');
  var sc=document.getElementById('statusChips'); sc.innerHTML='';
  ['','Fixed','Open','InProgress','KnownLimitation'].forEach(function(st){
    var c=document.createElement('span'); c.className='chip'+(statusFilter===st?' on':''); c.textContent=st||'All';
    c.onclick=function(){ statusFilter=st; kpis(); render(); }; sc.appendChild(c);
  });
}
function uiRender(){
  var b=document.getElementById('uirows'); if(!UI){ b.innerHTML='<tr><td colspan=6 class="muted">No UI test results found yet — run ui_tests.py.</td></tr>'; return; }
  UI.forEach(function(x,idx){
    var st={PASS:'s-Fixed',FAIL:'s-Open',SKIP:'s-KnownLimitation'}[x.status]||'';
    var tr=document.createElement('tr'); tr.className='uirow';
    tr.innerHTML='<td>'+(idx+1)+'</td><td class="area">'+esc(x.category)+'</td><td>'+esc(x.id)+'</td><td><span class="pill '+st+'">'+x.status+'</span></td><td class="muted">'+esc(x.issue||'')+'</td><td>'+esc(x.fix||'')+'</td>';
    b.appendChild(tr);
  });
}
function restStatusList(){ var s={}; REST.forEach(function(r){s[r.status]=(s[r.status]||0)+1;}); return s; }
function restKpis(){
  var s=restStatusList(); var k=document.getElementById('restkpis');
  function card(cls,n,l){ return '<div class="kpi '+cls+'"><div class="n">'+n+'</div><div class="l">'+l+'</div></div>'; }
  k.innerHTML=card('',REST.length,'Total')+card('fixed',s.REST||0,'On&nbsp;REST')+card('known',s.Hybrid||0,'Hybrid')+card('',s.ORDS||0,'ORDS&nbsp;kept')+card('open',s.Blocked||0,'Blocked');
  var sc=document.getElementById('restChips'); sc.innerHTML='';
  ['','REST','Hybrid','ORDS','Blocked'].forEach(function(st){
    var c=document.createElement('span'); c.className='chip'+(restFilter===st?' on':''); c.textContent=st||'All';
    c.onclick=function(){ restFilter=st; restKpis(); restRender(); }; sc.appendChild(c);
  });
  document.getElementById('restNote').textContent=DATA.rest_migrations_note||'';
}
function restRender(){
  var q=(document.getElementById('rq').value||'').toLowerCase();
  var b=document.getElementById('restrows'); b.innerHTML='';
  REST.filter(function(r){
    if(restFilter && r.status!==restFilter) return false;
    if(!q) return true;
    return (r.page+r.feature+r.before+r.after+(r.ref||'')).toLowerCase().indexOf(q)>=0;
  }).forEach(function(r){
    var tr=document.createElement('tr');
    tr.innerHTML='<td class="area">'+esc(r.page)+'</td><td><b>'+esc(r.feature)+'</b></td><td class="muted mono">'+esc(r.before)+'</td><td class="arrow">&rarr;</td><td class="mono">'+esc(r.after)+'</td><td><span class="pill s-'+r.status+'">'+r.status+'</span></td><td class="cm">'+esc(r.ref||'')+'</td>';
    b.appendChild(tr);
  });
}
function tblKpis(){
  var c={}; REDUN.forEach(function(r){c[r.decision]=(c[r.decision]||0)+1;});
  var redundant=(c.Drop||0)+(c.View||0);
  var k=document.getElementById('tblkpis');
  function card(cls,n,l){ return '<div class="kpi '+cls+'"><div class="n">'+n+'</div><div class="l">'+l+'</div></div>'; }
  k.innerHTML=card('',REDUN.length,'Total today')+card('open',redundant,'Redundant')+card('prog',c.Cache||0,'Thin&nbsp;cache')+card('known',c.Sync||0,'Sync&nbsp;(keep)')+card('fixed',c.Keep||0,'Kept (PR_*)');
  var sc=document.getElementById('tblChips'); sc.innerHTML='';
  ['','Drop','View','Cache','Sync','Keep'].forEach(function(st){
    var c2=document.createElement('span'); c2.className='chip'+(tblFilter===st?' on':''); c2.textContent=st||'All';
    c2.onclick=function(){ tblFilter=st; tblKpis(); tblRender(); }; sc.appendChild(c2);
  });
  document.getElementById('tblNote').textContent=DATA.redundant_tables_note||'';
}
function tblRender(){
  var q=(document.getElementById('tq').value||'').toLowerCase();
  var b=document.getElementById('tblrows'); b.innerHTML='';
  REDUN.filter(function(r){
    if(tblFilter && r.decision!==tblFilter) return false;
    if(!q) return true;
    return (r.table+r.replaced_by+r.decision+r.group).toLowerCase().indexOf(q)>=0;
  }).forEach(function(r){
    var arrow=r.decision==='Keep'?'':'<span class="arrow">&rarr;</span>';
    var tr=document.createElement('tr');
    tr.innerHTML='<td class="mono">'+esc(r.table)+'</td><td><span class="pill s-'+r.decision+'">'+r.decision+'</span></td><td class="arrow">'+arrow+'</td><td class="mono">'+esc(r.replaced_by)+'</td><td class="muted">'+esc(r.group)+'</td>';
    b.appendChild(tr);
  });
}
function oicKpis(){
  var sc=OIC.screens||[]; var c={};
  sc.forEach(function(s){c[s.verdict]=(c[s.verdict]||0)+1;});
  var k=document.getElementById('oickpis');
  function card(cls,n,l){ return '<div class="kpi '+cls+'"><div class="n">'+n+'</div><div class="l">'+l+'</div></div>'; }
  k.innerHTML=card('',sc.length,'Screens')+card('fixed',c.DirectREST||0,'Direct&nbsp;REST')+card('prog',c.WriteThrough||0,'Write-through')+card('known',(c.Hybrid||0)+(c.AppOwned||0),'App&nbsp;/&nbsp;Hybrid')+card('open',c.KeepOIC||0,'Keep&nbsp;OIC');
  document.getElementById('oicNote').textContent=OIC.note||'';
  var ch=document.getElementById('oicChips'); ch.innerHTML='';
  ['','DirectREST','WriteThrough','Hybrid','AppOwned','KeepOIC'].forEach(function(v){
    var x=document.createElement('span'); x.className='chip'+(oicVerdictFilter===v?' on':''); x.textContent=v||'All';
    x.onclick=function(){ oicVerdictFilter=v; oicKpis(); oicRender(); }; ch.appendChild(x);
  });
  var cch=document.getElementById('oicColChips'); cch.innerHTML='';
  ['','ERP','APP','HYBRID','EXPEDITE'].forEach(function(v){
    var x=document.createElement('span'); x.className='chip'+(oicSrcFilter===v?' on':''); x.textContent=v||'All';
    x.onclick=function(){ oicSrcFilter=v; oicColRender(); }; cch.appendChild(x);
  });
}
function oicRender(){
  var q=(document.getElementById('oq').value||'').toLowerCase();
  var b=document.getElementById('oicrows'); b.innerHTML='';
  (OIC.screens||[]).filter(function(s){
    if(oicVerdictFilter && s.verdict!==oicVerdictFilter) return false;
    if(!q) return true;
    return (s.page+s.reads+s.approach+s.remove+s.oic).toLowerCase().indexOf(q)>=0;
  }).forEach(function(s){
    var tr=document.createElement('tr');
    tr.innerHTML='<td class="area">'+esc(s.page)+'</td><td class="muted mono">'+esc(s.reads)+'</td><td>'+esc(s.oic)+'</td><td>'+esc(s.approach)+'</td><td class="muted">'+esc(s.remove)+'</td><td><span class="pill '+s.cls+'">'+esc(s.verdict)+'</span></td>';
    b.appendChild(tr);
  });
}
function oicColRender(){
  var q=(document.getElementById('ocq').value||'').toLowerCase();
  var b=document.getElementById('oiccrows'); b.innerHTML='';
  (OIC.columns||[]).filter(function(c){
    if(oicSrcFilter && c.src!==oicSrcFilter) return false;
    if(!q) return true;
    return (c.page+c.col+c.src+c.frm).toLowerCase().indexOf(q)>=0;
  }).forEach(function(c){
    var tr=document.createElement('tr');
    tr.innerHTML='<td class="area">'+esc(c.page)+'</td><td><b>'+esc(c.col)+'</b></td><td><span class="pill '+c.cls+'">'+esc(c.src)+'</span></td><td class="muted mono">'+esc(c.frm)+'</td>';
    b.appendChild(tr);
  });
}
function enhRender(){
  var b=document.getElementById('enhrows'); b.innerHTML='';
  ENH.forEach(function(e){
    var tr=document.createElement('tr');
    tr.innerHTML='<td class="mono">'+esc(e.id||'')+'</td><td class="muted">'+esc(e.date||'')+'</td><td class="area">'+esc(e.area||'')+'</td><td><b>'+esc(e.feature||'')+'</b></td><td class="muted">'+esc(e.old_app||'')+'</td><td class="muted">'+esc(e.depends_on||'')+'</td><td><span class="pill s-'+esc(e.status||'backlog')+'">'+esc(e.status||'backlog')+'</span></td>';
    b.appendChild(tr);
  });
}
(function(){
  var tabs=document.querySelectorAll('#tabs .tab');
  tabs.forEach(function(t){ t.onclick=function(){
    tabs.forEach(function(x){x.classList.remove('on');}); t.classList.add('on');
    document.querySelectorAll('.pane').forEach(function(p){p.classList.remove('on');});
    document.getElementById(t.getAttribute('data-pane')).classList.add('on');
  }; });
})();
kpis(); render(); uiRender(); restKpis(); restRender(); tblKpis(); tblRender(); oicKpis(); oicRender(); oicColRender(); enhRender();
</script></body></html>"""


def main():
    data = json.load(open(ISSUES, encoding="utf-8"))
    if "--add" in sys.argv:
        add_interactive(data)
        data = json.load(open(ISSUES, encoding="utf-8"))
    ui = latest_ui_results()
    ui_rows = ui["rows"] if ui else None
    ui_file = ("(" + ui["file"] + ")") if ui else ""
    n_fixed = sum(1 for i in data["issues"] if i["status"] == "Fixed")
    html = (HTML
            .replace("__PROJECT__", data.get("project", "ProcureRite"))
            .replace("__WHEN__", datetime.datetime.now().strftime("%Y-%m-%d %H:%M"))
            .replace("__UICOUNT__", "%d issues tracked · %d fixed" % (len(data["issues"]), n_fixed))
            .replace("__UIFILE__", ui_file)
            .replace("__DATA__", json.dumps(data))
            .replace("__UI__", json.dumps(ui_rows)))
    open(OUT, "w", encoding="utf-8").write(html)
    print("wrote " + OUT + "  (%d issues, %d fixed)" % (len(data["issues"]), n_fixed))


if __name__ == "__main__":
    main()
