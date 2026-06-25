# -*- coding: utf-8 -*-
"""Generate remaining ProcureRite Redwood pages (table + form) consistently."""
import json, os

APP = r"E:\ProcureRiteVbs\Rework\main\webApps\vbredwoodapp"
PAGES = os.path.join(APP, "flows", "main", "pages")
DATA = os.path.join(APP, "resources", "data")
FLOW = os.path.join(APP, "flows", "main", "main-flow.json")
SHELL = os.path.join(APP, "pages", "shell-page.json")

CR = "/* Copyright (c) 2026, Oracle and/or its affiliates */\n"

def w(path, content):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(content)

# ---------- shared chain templates ----------
def vbenter(page_id):
    return CR + ("define(['vb/action/actionChain'],(ActionChain)=>{'use strict';\n"
      "class VbEnterChain extends ActionChain{async run(context){"
      "context.$application.variables.activeNavTab='%s';}}return VbEnterChain;});\n" % page_id)

def gotoparent():
    return CR + ("define(['vb/action/actionChain','vb/action/actions'],(ActionChain,Actions)=>{'use strict';\n"
      "class GoToParentChain extends ActionChain{async run(context){"
      "await Actions.navigateToPage(context,{page:'main-project-procurement-plan'});}}return GoToParentChain;});\n")

def toast_action(msg):
    return CR + ("define(['vb/action/actionChain','vb/action/actions'],(ActionChain,Actions)=>{'use strict';\n"
      "class PrimaryActionChain extends ActionChain{async run(context){"
      "await Actions.fireEvent(context,{event:'application:spShowToast',payload:{detail:{message:'%s'}}});}}"
      "return PrimaryActionChain;});\n" % msg)

def secondary_chain(label_map):
    body = ";\n        ".join(["'%s':'%s'" % (k, v) for k, v in label_map.items()])
    return CR + ("define(['vb/action/actionChain','vb/action/actions'],(ActionChain,Actions)=>{'use strict';\n"
      "class SecondaryActionChain extends ActionChain{async run(context,{detail}){\n"
      "  const id=detail&&(detail.secondaryItem||detail.id);\n"
      "  const labels={%s};\n"
      "  await Actions.fireEvent(context,{event:'application:spShowToast',payload:{detail:{message:labels[id]||('Action: '+id)}}});\n"
      "}}return SecondaryActionChain;});\n" % body)

def filter_chain(datavar, extra_fields, keyword_fields, has_meta=True):
    extra = "".join(["      if(selected.%s) rows=rows.filter(r=>r.%s===selected.%s);\n" % (f, f, f) for f in extra_fields])
    kw = json.dumps(keyword_fields)
    cascade = ""
    if has_meta:
        cascade = (
        "      const pn=selected.projectNumber||'';\n"
        "      if(pn!==$page.variables.lastProjectNumber){\n"
        "        const meta=($page.variables.projectMeta||{})[pn];\n"
        "        if(pn&&meta){\n"
        "          const ph={projectName:meta.projectName,businessUnit:(meta.businessUnits&&meta.businessUnits.length===1)?meta.businessUnits[0]:'',projectOrg:(meta.orgs&&meta.orgs.length===1)?meta.orgs[0]:''};\n"
        "          Object.keys(meta).forEach(k=>{if(['startDate','finishDate','status','projectManager','plannedCostTotal','orderedTotal'].indexOf(k)>=0)ph[k]=meta[k];});\n"
        "          $page.variables.planHeader=ph;\n"
        "          $page.variables.businessUnitArray=(meta.businessUnits||[]).map(v=>({value:v,label:v}));\n"
        "          $page.variables.projectOrgArray=(meta.orgs||[]).map(v=>({value:v,label:v}));\n"
        "        } else { $page.variables.planHeader={}; }\n"
        "        $page.variables.lastProjectNumber=pn;\n"
        "      }\n"
        "      const effBU=selected.businessUnit||$page.variables.planHeader.businessUnit;\n"
        "      const effOrg=selected.projectOrg||$page.variables.planHeader.projectOrg;\n"
        "      if(pn) rows=rows.filter(r=>r.projectNumber===pn);\n"
        "      if(effBU) rows=rows.filter(r=>r.businessUnit===effBU);\n"
        "      if(effOrg) rows=rows.filter(r=>r.projectOrg===effOrg);\n")
    return CR + (
      "define(['vb/action/actionChain','vb/action/actions'],(ActionChain,Actions)=>{'use strict';\n"
      "class FilterChain extends ActionChain{async run(context){\n"
      "  const {$page}=context;\n"
      "  if(!$page.variables.%sAllArray||!$page.variables.%sAllArray.length){$page.variables.%sAllArray=[...$page.variables.%sArray];}\n"
      "  const all=$page.variables.%sAllArray;\n"
      "  const selected={};let keyword='';\n"
      "  const collect=(c)=>{if(!c)return;if(c.text&&c.matchBy==='phrase'){keyword=c.text;return;}if(Array.isArray(c.criteria)){c.criteria.forEach(collect);return;}if(c.op==='$eq'){if(c.attribute){selected[c.attribute]=c.value;}else if(c.value&&typeof c.value==='object'){const k=Object.keys(c.value)[0];if(k)selected[k]=c.value[k];}}};\n"
      "  collect($page.variables.filterCriterion);\n"
      "  let rows=[...all];\n"
      "%s"
      "%s"
      "  if(keyword){const words=String(keyword).toLowerCase().split(/\\s+/).filter(Boolean);const KW=%s;rows=rows.filter(item=>words.some(w=>KW.some(f=>item[f]&&String(item[f]).toLowerCase().includes(w))));}\n"
      "  $page.variables.%sArray=rows;\n"
      "}}return FilterChain;});\n" % (datavar, datavar, datavar, datavar, datavar, cascade, extra, kw, datavar))

def page_module(status_map):
    # status_map: {statusValue: 'good'|'warn'|'bad'|'info'}
    entries = ",".join(["'%s':'%s'" % (k, v) for k, v in status_map.items()])
    return CR + (
      "define([],function(){'use strict';\n"
      "var PageModule=function(){};\n"
      "PageModule.prototype.formatCurrency=function(a,c){if(a==null)return '';return (c||'USD')+' '+Number(a).toLocaleString();};\n"
      "var SM={%s};\n"
      "PageModule.prototype.statusClass=function(s){return 'pr-badge pr-badge-'+(SM[s]||'info');};\n"
      "return PageModule;});\n" % entries)

BADGE_CSS = (
  ".pr-badge{border-radius:12px;padding:4px 12px;display:inline-block;font-weight:600;font-size:0.82rem;}\n"
  ".pr-badge-info{background-color:#e3f2fd;color:#1565c0;}\n"
  ".pr-badge-good{background-color:var(--oj-core-bg-success-subtle,#e5fdf4);color:var(--oj-core-text-color-success,#007a33);}\n"
  ".pr-badge-warn{background-color:#fff8e1;color:#B45309;}\n"
  ".pr-badge-bad{background-color:var(--oj-core-bg-danger-subtle,#fdeded);color:var(--oj-core-text-color-danger,#c12e2a);}\n")

def header_css(prefix):
    return (
      ".%s-plan-header{display:flex;flex-wrap:wrap;gap:12px 40px;padding:12px 4px;border-bottom:1px solid var(--oj-core-divider-color,#e5e7eb);}\n"
      ".%s-field{display:flex;flex-direction:column;min-width:150px;}\n"
      ".%s-field-label{font-size:0.72rem;color:var(--oj-core-text-color-secondary,#637387);margin-bottom:2px;}\n"
      ".%s-field-value{font-size:0.95rem;font-weight:600;color:var(--oj-core-text-color-primary,#1f2937);}\n" % (prefix, prefix, prefix, prefix))

# ---------- table page builder ----------
def build_table_page(spec):
    pid = spec["id"]; pf = "main-%s-page" % pid.replace("main-", "")
    base = pid  # e.g. main-delivery-tracker
    fileb = base + "-page"
    prefix = spec["prefix"]; dv = spec["datavar"]
    chains_dir = os.path.join(PAGES, fileb + "-chains")

    # header fields
    hdr_fields = spec.get("headerFields", [["projectName","Project Name"],["businessUnit","Business Unit"],["projectOrg","Project Organization"],["projectManager","Project Manager"]])
    hdr_html = "\n".join([
      '        <div class="%s-field"><span class="%s-field-label">%s</span>\n'
      '          <span class="%s-field-value"><oj-bind-text value="[[ $variables.planHeader.%s%s ]]"></oj-bind-text></span></div>'
      % (prefix, prefix, lbl, prefix, key, (" || 'Select Business Unit'" if key=="businessUnit" else (" || 'Select Organization'" if key=="projectOrg" else ""))) for key, lbl in hdr_fields])

    # columns
    cols = []
    tmpl_html = []
    for c in spec["columns"]:
        if c.get("kind") == "itemdesc":
            cols.append('{"headerText":"%s","template":"itemDescTemplate","headerClassName":"list-header-label","weight":3,"minWidth":190}' % c["h"])
        elif c.get("kind") == "status":
            cols.append('{"headerText":"%s","template":"statusTemplate","headerClassName":"list-header-label","width":%d}' % (c["h"], c.get("w",140)))
        elif c.get("kind") == "cur":
            cols.append('{"headerText":"%s","template":"%sTemplate","headerClassName":"list-header-label","width":%d}' % (c["h"], c["f"], c.get("w",120)))
        else:
            cols.append('{"headerText":"%s","field":"%s","headerClassName":"list-header-label","width":%d}' % (c["h"], c["f"], c.get("w",120)))
    tmpl_html.append('      <template slot="itemDescTemplate" data-oj-as="cell"><span class="oj-typography-body-md oj-typography-semi-bold"><oj-bind-text value="[[ cell.row.itemDescription ]]"></oj-bind-text></span></template>')
    for c in spec["columns"]:
        if c.get("kind") == "cur":
            tmpl_html.append('      <template slot="%sTemplate" data-oj-as="cell"><span class="oj-typography-body-sm"><oj-bind-text value="[[ $functions.formatCurrency(cell.row.%s, cell.row.currency) ]]"></oj-bind-text></span></template>' % (c["f"], c["f"]))
    tmpl_html.append('      <template slot="statusTemplate" data-oj-as="cell"><span :class="[[ $functions.statusClass(cell.row.status) ]]"><oj-bind-text value="[[ cell.row.status ]]"></oj-bind-text></span></template>')

    sec = ""
    sec_listener = ""
    if spec.get("secondary"):
        sec = '\n  secondary-actions="[[ $variables.secondaryActions ]]"\n  on-sp-secondary-action="[[ $listeners.secondaryActionChain ]]"'
    sugg = json.dumps([f["name"] for f in spec["filters"]])

    html = (CR.replace("/*","<!--").replace("*/","-->") +
      '<oj-sp-general-overview-page id="oj_%s_gop" display-options.responsive-padding="off" display-mode="mixed"\n'
      '  page-title="[[ $variables.pageTitle ]]" page-subtitle="[[ $variables.pageSubtitle ]]"\n'
      '  primary-action.label="%s" primary-action.display="on"%s\n'
      '  contextual-info="[[ $variables.contextualInfo ]]" badge="[[ $variables.badge ]]"\n'
      '  on-sp-go-to-parent="[[ $listeners.goToParentChain ]]" on-sp-primary-action="[[ $listeners.primaryActionChain ]]"\n'
      '  class="oj-sm-width-full" style="--oj-sp-general-overview-page-max-width: 90%% !important;">\n\n'
      '  <div class="oj-flex oj-sm-flex-direction-column oj-sm-width-full oj-sm-gap-4x" slot="main" style="max-width:100%% !important;">\n\n'
      '    <oj-sp-smart-search filter-criterion="{{ $variables.filterCriterion }}"\n'
      '      on-filter-criterion-changed="[[ $listeners.filterCriterionChanged ]]"\n'
      '      search-context="[[ $variables.searchContext ]]" search-config="[[ $variables.searchConfiguration.provider ]]"\n'
      "      suggestion-filters='%s' placeholder=\"%s\">\n"
      '    </oj-sp-smart-search>\n\n'
      '    <oj-bind-if test="[[ $variables.planHeader.projectName ]]">\n'
      '      <div class="%s-plan-header">\n%s\n      </div>\n'
      '    </oj-bind-if>\n\n'
      '    <oj-table id="%sTable" data="[[ $variables.%sADP ]]" class="oj-sm-width-full"\n'
      '      horizontal-grid-visible="enabled" vertical-grid-visible="disabled"\n'
      '      scroll-policy="loadMoreOnScroll" scroll-policy-options.fetch-size="25"\n'
      "      selection-mode='{\"row\":\"%s\",\"column\":\"none\"}'\n"
      "      columns='[%s]'>\n\n"
      '%s\n\n'
      '    </oj-table>\n\n'
      '  </div>\n</oj-sp-general-overview-page>\n'
      % (prefix, spec["primary"], sec, sugg, spec["placeholder"], prefix, hdr_html, dv, dv,
         spec.get("rowmode","none"), ",".join(cols), "\n".join(tmpl_html)))

    # JSON
    filt_ctx = {}
    for f in spec["filters"]:
        filt_ctx[f["name"]] = {"label": f["label"], "options": {"optionsData": "[[ $page.variables.%s ]]" % f["adp"], "optionsKeys": {"label": "label", "value": "value"}}}
    variables = {
      "pageTitle": {"type":"string","defaultValue":spec["title"]},
      "pageSubtitle": {"type":"string","defaultValue":spec["subtitle"]},
      "contextualInfo": {"type":"any[]","defaultValue":[{"label":k,"value":v} for k,v in spec["kpis"]]},
      "badge": {"type":"object","defaultValue":{"text":spec["badge"],"status":"info"}},
      "planHeader": {"type":"object","defaultValue":spec.get("planHeaderDefault",{"projectName":"","businessUnit":"","projectOrg":"","projectManager":""})},
      "lastProjectNumber": {"type":"string","defaultValue":""},
      "projectMeta": {"type":"object","defaultValue":spec["projectMeta"]},
      "filterCriterion": {"type":"any"},
      "searchConfiguration": {"type":"oj-sp/smart-search/strategies/JsonSearchConfigProviderFactory","defaultValue":{"url":"[[ $application.path + 'resources/data/%s' ]]" % spec["config"]}},
      "searchContext": {"type":"object","defaultValue":{"$search":{"filters":filt_ctx}}},
      dv+"Array": {"type":"any[]","defaultValue":spec["rows"]},
      dv+"AllArray": {"type":"any[]","defaultValue":[]},
      dv+"ADP": {"type":"vb/ArrayDataProvider2","defaultValue":{"itemType":"any","keyAttributes":"id","data":"{{ $page.variables.%sArray }}" % dv}},
    }
    for ov in spec["optionVars"]:
        variables[ov["arr"]] = {"type":"any[]","defaultValue":ov["vals"]}
        variables[ov["adp"]] = {"type":"vb/ArrayDataProvider2","defaultValue":{"itemType":"any","keyAttributes":"value","data":"{{ $page.variables.%s }}" % ov["arr"]}}
    if spec.get("secondary"):
        variables["secondaryActions"] = {"type":"object[]","defaultValue":spec["secondary"]}
    listeners = {
      "vbEnter":{"chains":[{"chain":"vbEnterChain"}]},
      "spGoToParent":{"chains":[{"chainId":"goToParentChain"}]},
      "spPrimaryAction":{"chains":[{"chainId":"primaryActionChain"}]},
      "filterCriterionChanged":{"chains":[{"chain":"filterChain"}]},
    }
    chains = {}
    if spec.get("secondary"):
        listeners["spSecondaryAction"]={"chains":[{"chainId":"secondaryActionChain","parameters":{"detail":"{{ $event.detail }}"}}]}
        chains["secondaryActionChain"]={"variables":{"detail":{"type":"any","input":"fromCaller","required":True}}}
    pjson = {
      "title": spec["title"], "description": spec["subtitle"]+" (mock data pending ORDS/Fusion).",
      "variables": variables, "metadata": {}, "types": {}, "chains": chains,
      "eventListeners": listeners,
      "imports": {"components": {
        "oj-sp-general-overview-page": {"path":"oj-sp/general-overview-page/loader"},
        "oj-sp-smart-search": {"path":"oj-sp/smart-search/loader"},
        "oj-table": {"path":"ojs/ojtable"},
        "oj-bind-text": {"path":"ojs/ojknockout"},
        "oj-bind-if": {"path":"ojs/ojknockout"}}}
    }

    w(os.path.join(PAGES, fileb+".html"), html)
    w(os.path.join(PAGES, fileb+".json"), json.dumps(pjson, indent=2))
    w(os.path.join(PAGES, fileb+".js"), page_module(spec["statusMap"]))
    w(os.path.join(PAGES, fileb+".css"), header_css(prefix)+"\n"+BADGE_CSS)
    w(os.path.join(chains_dir, "vbEnterChain.js"), vbenter(pid))
    w(os.path.join(chains_dir, "goToParentChain.js"), gotoparent())
    w(os.path.join(chains_dir, "primaryActionChain.js"), toast_action(spec["primaryMsg"]))
    if spec.get("secondary"):
        w(os.path.join(chains_dir, "secondaryActionChain.js"), secondary_chain(spec["secondaryMsg"]))
    extra_fields = [f["field"] for f in spec["filters"] if f["field"] not in ("projectNumber","businessUnit","projectOrg")]
    w(os.path.join(chains_dir, "filterChain.js"), filter_chain(dv, extra_fields, spec["keyword"], has_meta=True))
    # search config
    cfg_filters = {}
    for f in spec["filters"]:
        cfg_filters[f["name"]] = {"type":"oj-sp/smart-search/default-filters/SelectSingleFilter","label":f["label"],
          "options":{"field":f["field"],"optionsData":"[[ $search.filters.%s.options.optionsData ]]"%f["name"],"optionsKeys":"[[ $search.filters.%s.options.optionsKeys ]]"%f["name"]},"data":{}}
    w(os.path.join(DATA, spec["config"]), json.dumps({"description":spec["title"]+" smart search configuration","options":{"keyword":"on"},"filters":cfg_filters}, indent=2))
    return pid, spec["title"], spec["navIcon"]

# ---------- form page builder ----------
def build_form_page(spec):
    pid = spec["id"]; fileb = pid + "-page"
    chains_dir = os.path.join(PAGES, fileb + "-chains")
    fields_html = []
    for fl in spec["fields"]:
        if fl["type"] == "select":
            fields_html.append('        <oj-select-single label-hint="%s" data="[[ $variables.%s ]]" item-text="label" value="{{ $variables.form.%s }}"></oj-select-single>' % (fl["label"], fl["adp"], fl["var"]))
        else:
            fields_html.append('        <oj-input-text label-hint="%s" value="{{ $variables.form.%s }}"></oj-input-text>' % (fl["label"], fl["var"]))
    html = (CR.replace("/*","<!--").replace("*/","-->") +
      '<oj-sp-general-overview-page id="oj_%s_gop" display-options.responsive-padding="off" display-mode="mixed"\n'
      '  page-title="[[ $variables.pageTitle ]]" page-subtitle="[[ $variables.pageSubtitle ]]"\n'
      '  primary-action.label="%s" primary-action.display="on"\n'
      '  badge="[[ $variables.badge ]]"\n'
      '  on-sp-go-to-parent="[[ $listeners.goToParentChain ]]" on-sp-primary-action="[[ $listeners.primaryActionChain ]]"\n'
      '  class="oj-sm-width-full" style="--oj-sp-general-overview-page-max-width: 90%% !important;">\n\n'
      '  <div class="oj-flex oj-sm-flex-direction-column oj-sm-width-full" slot="main" style="max-width:100%% !important;">\n'
      '    <div class="oj-panel oj-sm-padding-4x">\n'
      '      <oj-form-layout max-columns="2" label-edge="top" direction="row">\n%s\n      </oj-form-layout>\n'
      '    </div>\n  </div>\n</oj-sp-general-overview-page>\n'
      % (spec["prefix"], spec["primary"], "\n".join(fields_html)))
    variables = {
      "pageTitle":{"type":"string","defaultValue":spec["title"]},
      "pageSubtitle":{"type":"string","defaultValue":spec["subtitle"]},
      "badge":{"type":"object","defaultValue":{"text":spec["badge"],"status":"info"}},
      "form":{"type":"object","defaultValue":spec["formDefault"]},
    }
    for ov in spec["optionVars"]:
        variables[ov["arr"]]={"type":"any[]","defaultValue":ov["vals"]}
        variables[ov["adp"]]={"type":"vb/ArrayDataProvider2","defaultValue":{"itemType":"any","keyAttributes":"value","data":"{{ $page.variables.%s }}"%ov["arr"]}}
    pjson = {
      "title":spec["title"],"description":spec["subtitle"]+" (mock pending ORDS/Fusion).",
      "variables":variables,"metadata":{},"types":{},"chains":{},
      "eventListeners":{
        "vbEnter":{"chains":[{"chain":"vbEnterChain"}]},
        "spGoToParent":{"chains":[{"chainId":"goToParentChain"}]},
        "spPrimaryAction":{"chains":[{"chainId":"primaryActionChain"}]}},
      "imports":{"components":{
        "oj-sp-general-overview-page":{"path":"oj-sp/general-overview-page/loader"},
        "oj-form-layout":{"path":"ojs/ojformlayout"},
        "oj-select-single":{"path":"ojs/ojselectsingle"},
        "oj-input-text":{"path":"ojs/ojinputtext"}}}
    }
    w(os.path.join(PAGES, fileb+".html"), html)
    w(os.path.join(PAGES, fileb+".json"), json.dumps(pjson, indent=2))
    w(os.path.join(PAGES, fileb+".js"), CR+"define([],function(){'use strict';var P=function(){};return P;});\n")
    w(os.path.join(chains_dir, "vbEnterChain.js"), vbenter(pid))
    w(os.path.join(chains_dir, "goToParentChain.js"), gotoparent())
    w(os.path.join(chains_dir, "primaryActionChain.js"), toast_action(spec["primaryMsg"]))
    return pid, spec["title"], spec["navIcon"]

# ============ SPECS ============
META2 = {
  "P012025": {"projectName":"Pinnacle Park Project","businessUnits":["US1 Business Unit"],"orgs":["Consulting US"],"projectManager":"Rite Developer"},
  "P012026": {"projectName":"Riverside Expansion","businessUnits":["US1 Business Unit","UK Business Unit"],"orgs":["OAK PPM","Consulting US"],"projectManager":"A. Kumar"}
}
PNUM = {"arr":"projectNumberArray","adp":"projectNumberADP","vals":[{"value":"P012025","label":"P012025"},{"value":"P012026","label":"P012026"}]}
BU = {"arr":"businessUnitArray","adp":"businessUnitADP","vals":[{"value":"US1 Business Unit","label":"US1 Business Unit"},{"value":"UK Business Unit","label":"UK Business Unit"}]}
ORG = {"arr":"projectOrgArray","adp":"projectOrgADP","vals":[{"value":"Consulting US","label":"Consulting US"},{"value":"OAK PPM","label":"OAK PPM"}]}
REQNUM = {"arr":"reqNumberArray","adp":"reqNumberADP","vals":[{"value":"REQ-100245","label":"REQ-100245"},{"value":"REQ-100250","label":"REQ-100250"},{"value":"REQ-100251","label":"REQ-100251"}]}
PONUM = {"arr":"poNumberArray","adp":"poNumberADP","vals":[{"value":"US165224","label":"US165224"},{"value":"US165226","label":"US165226"},{"value":"US165236","label":"US165236"},{"value":"US165240","label":"US165240"}]}
SUP = {"arr":"supplierArray","adp":"supplierADP","vals":[{"value":"EIP Inc","label":"EIP Inc"},{"value":"FEC","label":"FEC"}]}
def base_filters():
    return [
      {"name":"ProjectNumberFilter","label":"Project Number","field":"projectNumber","adp":"projectNumberADP"},
      {"name":"BusinessUnitFilter","label":"Business Unit","field":"businessUnit","adp":"businessUnitADP"},
      {"name":"ProjectOrgFilter","label":"Project Organization","field":"projectOrg","adp":"projectOrgADP"},
    ]
def base_pc(extra_rows):
    r=[]
    common={"projectNumber":"P012025","businessUnit":"US1 Business Unit","projectOrg":"Consulting US"}
    for i,row in enumerate(extra_rows,1):
        d=dict(common); d["id"]=i; d.update(row); r.append(d)
    return r

results=[]

# 1. Delivery Tracker
results.append(build_table_page({
  "id":"main-delivery-tracker","prefix":"dt","datavar":"delivery","config":"delivery-tracker-search-config.json",
  "title":"Delivery Tracker","subtitle":"Promised vs actual delivery timelines",
  "kpis":[("PO Lines","6"),("On Time","3"),("Delayed","1"),("Delivered","2")],"badge":"Tracking",
  "primary":"Export","primaryMsg":"Exporting delivery tracker...","navIcon":"oj-ux-ico-truck","placeholder":"Search by PO number, item, supplier - or add filters",
  "projectMeta":META2,"optionVars":[PNUM,BU,ORG],"filters":base_filters(),"keyword":["poNumber","itemNumber","itemDescription","supplier"],"rowmode":"none",
  "columns":[{"h":"PO Number","f":"poNumber","w":120},{"h":"Item","f":"itemNumber","w":120},{"h":"Item Description","kind":"itemdesc"},
    {"h":"Supplier","f":"supplier","w":120},{"h":"Buyer","f":"buyer","w":130},{"h":"Line Status","f":"lineStatus","w":120},
    {"h":"PO Creation","f":"poCreationDate","w":120},{"h":"Need By","f":"needByDate","w":120},{"h":"Promised","f":"promisedDate","w":120},
    {"h":"Actual","f":"actualDate","w":120},{"h":"Status","kind":"status","w":120}],
  "statusMap":{"Delivered":"good","Delayed":"bad","On Time":"info","Open":"info"},
  "rows":base_pc([
    {"poNumber":"US165224","itemNumber":"AS00106","itemDescription":"Alliance 7 Pro","supplier":"EIP Inc","buyer":"Developer, Rite","lineStatus":"CLOSED","poCreationDate":"24-Apr-2025","needByDate":"25-Apr-2025","promisedDate":"30-Apr-2025","actualDate":"30-Apr-2025","status":"Delivered"},
    {"poNumber":"US165225","itemNumber":"AS00106","itemDescription":"Alliance 7 Pro","supplier":"EIP Inc","buyer":"AJITH","lineStatus":"OPEN","poCreationDate":"24-Apr-2025","needByDate":"28-Apr-2025","promisedDate":"28-Apr-2025","actualDate":"","status":"On Time"},
    {"poNumber":"US165226","itemNumber":"AS00106","itemDescription":"Alliance 7 Pro","supplier":"FEC","buyer":"Developer, Rite","lineStatus":"OPEN","poCreationDate":"24-Apr-2025","needByDate":"08-May-2025","promisedDate":"13-May-2025","actualDate":"","status":"Delayed"},
    {"poNumber":"US165236","itemNumber":"AS00103","itemDescription":"Blue Hat Enterprise","supplier":"FEC","buyer":"Developer, Rite","lineStatus":"CLOSED","poCreationDate":"24-Apr-2025","needByDate":"29-Apr-2025","promisedDate":"30-Apr-2025","actualDate":"30-Apr-2025","status":"Delivered"},
    {"poNumber":"US165240","itemNumber":"AS00110","itemDescription":"Edge Router X","supplier":"EIP Inc","buyer":"Developer, Rite","lineStatus":"OPEN","poCreationDate":"25-Apr-2025","needByDate":"18-May-2025","promisedDate":"18-May-2025","actualDate":"","status":"On Time"},
  ]),
}))

# 4. Supply Plan Exceptions
results.append(build_table_page({
  "id":"main-supply-plan-exceptions","prefix":"spe","datavar":"exceptions","config":"supply-exceptions-search-config.json",
  "title":"Supply Plan Exceptions","subtitle":"Supply / plan exceptions needing attention",
  "kpis":[("Exceptions","5"),("Critical","2"),("Open","3"),("Resolved","2")],"badge":"Exceptions",
  "primary":"Export","primaryMsg":"Exporting exceptions...","navIcon":"oj-ux-ico-warning","placeholder":"Search by item, task, exception - or add filters",
  "projectMeta":META2,"optionVars":[PNUM,BU,ORG],"filters":base_filters(),"keyword":["itemNumber","itemDescription","exceptionType"],
  "rowmode":"none",
  "columns":[{"h":"Item","f":"itemNumber","w":120},{"h":"Item Description","kind":"itemdesc"},{"h":"Task","f":"taskName","w":140},
    {"h":"Exception Type","f":"exceptionType","w":180},{"h":"Severity","f":"severity","w":110},{"h":"Buyer","f":"buyer","w":140},{"h":"Status","kind":"status","w":130}],
  "statusMap":{"Open":"bad","Resolved":"good","In Review":"warn"},
  "rows":base_pc([
    {"itemNumber":"AS00106","itemDescription":"Alliance 7 Pro","taskName":"Site Analysis","exceptionType":"On-hand shortage","severity":"High","buyer":"Developer, Rite","status":"Open"},
    {"itemNumber":"AS00107","itemDescription":"Alliance 7 Ultimate","taskName":"Site Analysis","exceptionType":"Lead time risk","severity":"Medium","buyer":"AJITH","status":"In Review"},
    {"itemNumber":"AS00103","itemDescription":"Blue Hat Enterprise","taskName":"Implementation","exceptionType":"Supplier delay","severity":"High","buyer":"Developer, Rite","status":"Open"},
    {"itemNumber":"AS00110","itemDescription":"Edge Router X","taskName":"Rollout","exceptionType":"Price variance","severity":"Low","buyer":"Developer, Rite","status":"Resolved"},
  ]),
}))

# 5. Oracle Requisition
results.append(build_table_page({
  "id":"main-oracle-requisition","prefix":"req","datavar":"reqLines","config":"oracle-req-search-config.json",
  "title":"Oracle Requisition","subtitle":"Read-only requisition drill-back from Oracle",
  "kpis":[("Requisitions","4"),("Approved","2"),("Pending","1"),("Incomplete","1")],"badge":"Drill-back",
  "primary":"Refresh ERP Details","primaryMsg":"Refreshing ERP details...","navIcon":"oj-ux-ico-purchase-request","placeholder":"Search by requisition, item - or add filters",
  "projectMeta":META2,"optionVars":[PNUM,BU,ORG,REQNUM],
  "filters":base_filters()+[{"name":"ReqNumberFilter","label":"Requisition Number","field":"reqNumber","adp":"reqNumberADP"}],
  "keyword":["reqNumber","itemNumber","itemDescription"],"rowmode":"none",
  "columns":[{"h":"Requisition #","f":"reqNumber","w":140},{"h":"Line","f":"lineNumber","w":70},{"h":"Item","f":"itemNumber","w":120},
    {"h":"Item Description","kind":"itemdesc"},{"h":"Quantity","f":"quantity","w":90},{"h":"Price","kind":"cur","f":"price","w":110},
    {"h":"Preparer","f":"preparer","w":140},{"h":"Requester","f":"requester","w":140},{"h":"Status","kind":"status","w":130}],
  "statusMap":{"Approved":"good","Pending":"warn","Incomplete":"info","Rejected":"bad"},
  "rows":base_pc([
    {"reqNumber":"REQ-100245","lineNumber":1,"itemNumber":"AS00106","itemDescription":"Alliance 7 Pro","quantity":30,"price":80,"currency":"USD","preparer":"Rite Dev","requester":"PM Park","status":"Approved"},
    {"reqNumber":"REQ-100250","lineNumber":1,"itemNumber":"AS00110","itemDescription":"Edge Router X","quantity":12,"price":35,"currency":"USD","preparer":"Rite Dev","requester":"PM Park","status":"Pending"},
    {"reqNumber":"REQ-100251","lineNumber":2,"itemNumber":"AS00107","itemDescription":"Alliance 7 Ultimate","quantity":10,"price":98,"currency":"USD","preparer":"AJITH","requester":"PM Park","status":"Incomplete"},
    {"reqNumber":"REQ-100245","lineNumber":2,"itemNumber":"AS00103","itemDescription":"Blue Hat Enterprise","quantity":6,"price":716,"currency":"USD","preparer":"Rite Dev","requester":"PM Park","status":"Approved"},
  ]),
}))
# add reqNumber option var
def add_optvar(spec_idx, arr, adp, vals): pass

# 6. Oracle Purchase Order
results.append(build_table_page({
  "id":"main-oracle-po","prefix":"po","datavar":"poLines","config":"oracle-po-search-config.json",
  "title":"Oracle Purchase Order","subtitle":"Read-only purchase order drill-back from Oracle",
  "kpis":[("POs","5"),("Open","3"),("Closed","1"),("On Hold","1")],"badge":"Drill-back",
  "primary":"Refresh ERP Details","primaryMsg":"Refreshing ERP details...","navIcon":"oj-ux-ico-purchase-order","placeholder":"Search by PO, item, supplier - or add filters",
  "projectMeta":META2,"optionVars":[PNUM,BU,ORG,PONUM,SUP],
  "filters":base_filters()+[{"name":"PONumberFilter","label":"PO Number","field":"poNumber","adp":"poNumberADP"},{"name":"SupplierFilter","label":"Supplier","field":"supplier","adp":"supplierADP"}],
  "keyword":["poNumber","itemNumber","itemDescription","supplier"],"rowmode":"none",
  "columns":[{"h":"PO Number","f":"poNumber","w":130},{"h":"Line","f":"lineNumber","w":70},{"h":"Item","f":"itemNumber","w":120},
    {"h":"Item Description","kind":"itemdesc"},{"h":"Quantity","f":"quantity","w":90},{"h":"Price","kind":"cur","f":"price","w":110},
    {"h":"Supplier","f":"supplier","w":120},{"h":"Buyer","f":"buyer","w":140},{"h":"Status","kind":"status","w":170}],
  "statusMap":{"OPEN":"info","CLOSED FOR RECEIVING":"good","INCOMPLETE":"warn","ON HOLD":"bad"},
  "rows":base_pc([
    {"poNumber":"US165224","lineNumber":1,"itemNumber":"AS00106","itemDescription":"Alliance 7 Pro","quantity":30,"price":80,"currency":"USD","supplier":"EIP Inc","buyer":"Developer, Rite","status":"OPEN"},
    {"poNumber":"US165226","lineNumber":1,"itemNumber":"AS00106","itemDescription":"Alliance 7 Pro","quantity":40,"price":4,"currency":"USD","supplier":"EIP Inc","buyer":"AJITH","status":"CLOSED FOR RECEIVING"},
    {"poNumber":"US165233","lineNumber":1,"itemNumber":"AS00103","itemDescription":"Blue Hat Enterprise","quantity":6,"price":716,"currency":"USD","supplier":"FEC","buyer":"Developer, Rite","status":"ON HOLD"},
    {"poNumber":"US165240","lineNumber":1,"itemNumber":"AS00110","itemDescription":"Edge Router X","quantity":12,"price":35,"currency":"USD","supplier":"EIP Inc","buyer":"Developer, Rite","status":"OPEN"},
  ]),
}))

# 2. Receiving
results.append(build_table_page({
  "id":"main-receiving","prefix":"rcv","datavar":"receiptLines","config":"receiving-search-config.json",
  "title":"Receiving","subtitle":"Receive material directly and sync to inventory",
  "kpis":[("Lines","5"),("Received","2"),("Partial","1"),("Pending","2")],"badge":"Receiving",
  "primary":"Create Receipt","primaryMsg":"Opening Receipt creation...","navIcon":"oj-ux-ico-product-received","placeholder":"Search by PO, item, supplier - or add filters",
  "projectMeta":META2,"optionVars":[PNUM,BU,ORG,PONUM],
  "filters":base_filters()+[{"name":"PONumberFilter","label":"PO Number","field":"poNumber","adp":"poNumberADP"}],
  "keyword":["poNumber","itemNumber","itemDescription","supplier"],"rowmode":"multiple",
  "columns":[{"h":"Task","f":"taskName","w":130},{"h":"Item","f":"itemNumber","w":120},{"h":"Item Description","kind":"itemdesc"},
    {"h":"Supplier","f":"supplier","w":120},{"h":"PO Number","f":"poNumber","w":120},{"h":"Ordered Qty","f":"orderedQty","w":100},
    {"h":"Qty Received","f":"qtyReceived","w":110},{"h":"UOM","f":"uom","w":70},{"h":"Org","f":"orgCode","w":90},{"h":"Status","kind":"status","w":120}],
  "statusMap":{"Received":"good","Partial":"warn","Pending":"info"},
  "rows":base_pc([
    {"taskName":"Site Analysis","itemNumber":"AS00106","itemDescription":"Alliance 7 Pro","supplier":"EIP Inc","poNumber":"US165224","orderedQty":30,"qtyReceived":30,"uom":"Ea","orgCode":"001","status":"Received"},
    {"taskName":"Site Analysis","itemNumber":"AS00106","itemDescription":"Alliance 7 Pro","supplier":"EIP Inc","poNumber":"US165226","orderedQty":40,"qtyReceived":20,"uom":"Ea","orgCode":"001","status":"Partial"},
    {"taskName":"Implementation","itemNumber":"AS00103","itemDescription":"Blue Hat Enterprise","supplier":"FEC","poNumber":"US165236","orderedQty":6,"qtyReceived":0,"uom":"Ea","orgCode":"001","status":"Pending"},
    {"taskName":"Rollout","itemNumber":"AS00110","itemDescription":"Edge Router X","supplier":"EIP Inc","poNumber":"US165240","orderedQty":12,"qtyReceived":0,"uom":"Ea","orgCode":"001","status":"Pending"},
  ]),
}))

# 3. Change History
results.append(build_table_page({
  "id":"main-change-history","prefix":"ch","datavar":"auditLines","config":"change-history-search-config.json",
  "title":"Change History","subtitle":"Plan line change / audit history",
  "kpis":[("Changes","6"),("Today","2"),("This Week","5"),("Users","3")],"badge":"Audit",
  "primary":"Export","primaryMsg":"Exporting change history...","navIcon":"oj-ux-ico-history","placeholder":"Search by item, task, user - or add filters",
  "projectMeta":META2,"optionVars":[PNUM,BU,ORG],
  "filters":base_filters(),"keyword":["itemNumber","itemDescription","taskName","updatedBy"],"rowmode":"none",
  "columns":[{"h":"Item","f":"itemNumber","w":120},{"h":"Item Description","kind":"itemdesc"},{"h":"Item Category","f":"itemCategory","w":150},
    {"h":"Task Number","f":"taskNumber","w":110},{"h":"Task Name","f":"taskName","w":140},{"h":"Modified Value","f":"modifiedValue","w":220},
    {"h":"Updated By","f":"updatedBy","w":140},{"h":"Date","f":"changeDate","w":120}],
  "statusMap":{},
  "rows":base_pc([
    {"itemNumber":"AS00106","itemDescription":"Alliance 7 Pro","itemCategory":"Software.Server","taskNumber":1,"taskName":"Site Analysis","modifiedValue":"Planned Qty 30 -> 35","updatedBy":"Rite Dev","changeDate":"02-May-2025"},
    {"itemNumber":"AS00107","itemDescription":"Alliance 7 Ultimate","itemCategory":"Software.Server","taskNumber":1,"taskName":"Site Analysis","modifiedValue":"Buyer set to AJITH","updatedBy":"AJITH","changeDate":"02-May-2025"},
    {"itemNumber":"AS00103","itemDescription":"Blue Hat Enterprise","itemCategory":"Hardware.Network","taskNumber":2,"taskName":"Implementation","modifiedValue":"Status -> Ready for Procurement","updatedBy":"PM Park","changeDate":"01-May-2025"},
    {"itemNumber":"AS00110","itemDescription":"Edge Router X","itemCategory":"Hardware.Network","taskNumber":3,"taskName":"Rollout","modifiedValue":"Supplier -> EIP Inc","updatedBy":"Rite Dev","changeDate":"30-Apr-2025"},
  ]),
}))

# Change History uses no status column -> remove status template usage: handled (no status col, but statusTemplate still emitted; harmless if unused). Keep.

# ---------- Admin form ----------
results.append(build_form_page({
  "id":"main-admin","prefix":"adm","title":"Application Maintenance","subtitle":"Configure PR / PO / Receipt / RFQ default values",
  "badge":"Admin","primary":"Save","primaryMsg":"Defaults saved.","navIcon":"oj-ux-ico-settings",
  "optionVars":[BU],
  "formDefault":{"businessUnit":"US1 Business Unit","prDefault":"","poDefault":"","receiptDefault":"","rfqDefault":""},
  "fields":[
    {"label":"Business Unit","type":"select","var":"businessUnit","adp":"businessUnitADP"},
    {"label":"PR Default (Requisition BU)","type":"text","var":"prDefault"},
    {"label":"PO Default (Style)","type":"text","var":"poDefault"},
    {"label":"Receipt Default (Routing)","type":"text","var":"receiptDefault"},
    {"label":"RFQ Default (Template)","type":"text","var":"rfqDefault"},
  ],
}))

# ---------- Item Creation form ----------
results.append(build_form_page({
  "id":"main-item-creation","prefix":"itm","title":"Item Creation","subtitle":"Create a new item in Oracle PIM",
  "badge":"PIM","primary":"Create Item","primaryMsg":"Item created in PIM.","navIcon":"oj-ux-ico-add-box",
  "optionVars":[BU,ORG,
    {"arr":"uomArray","adp":"uomADP","vals":[{"value":"Ea","label":"Ea"},{"value":"Box","label":"Box"}]},
    {"arr":"templateArray","adp":"templateADP","vals":[{"value":"Finished Goods","label":"Finished Goods"},{"value":"Purchased Item","label":"Purchased Item"}]},
    {"arr":"lifecycleArray","adp":"lifecycleADP","vals":[{"value":"Active","label":"Active"},{"value":"Design","label":"Design"}]}],
  "formDefault":{"businessUnit":"US1 Business Unit","organization":"Consulting US","template":"Purchased Item","lifecycle":"Active","uom":"Ea","itemNumber":"","description":"","category":""},
  "fields":[
    {"label":"Business Unit","type":"select","var":"businessUnit","adp":"businessUnitADP"},
    {"label":"Organization","type":"select","var":"organization","adp":"projectOrgADP"},
    {"label":"Item Template","type":"select","var":"template","adp":"templateADP"},
    {"label":"Lifecycle Phase","type":"select","var":"lifecycle","adp":"lifecycleADP"},
    {"label":"UOM","type":"select","var":"uom","adp":"uomADP"},
    {"label":"Item Number","type":"text","var":"itemNumber"},
    {"label":"Description","type":"text","var":"description"},
    {"label":"Category","type":"text","var":"category"},
  ],
}))

# ---------- register in flow + nav ----------
flow = json.load(open(FLOW, encoding="utf-8"))
for pid,title,icon in results:
    flow["pages"][pid] = {"path":"pages/%s-page" % pid}
json.dump(flow, open(FLOW,"w",encoding="utf-8"), indent=2)

shell = json.load(open(SHELL, encoding="utf-8"))
navdata = shell["variables"]["navigationItemsADP"]["defaultValue"]["data"]
existing = {d["id"] for d in navdata}
for pid,title,icon in results:
    if pid not in existing:
        navdata.append({"id":pid,"label":title,"icon":icon})
json.dump(shell, open(SHELL,"w",encoding="utf-8"), indent=2)

print("Generated pages:", ", ".join(p for p,_,_ in results))
