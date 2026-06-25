# -*- coding: utf-8 -*-
import json,os,base64,urllib.request,urllib.parse,ssl,re
ctx=ssl.create_default_context(); ctx.check_hostname=False; ctx.verify_mode=ssl.CERT_NONE
BASE="https://fa-etao-dev20-saasfademo1.ds-fa.oraclepdemos.com/fscmRestApi/resources/11.13.18.05/"
AUTH=base64.b64encode((os.environ["FU"]+":"+os.environ["FP"]).encode()).decode()
COLS=json.load(open('schema.json'))['cols']
def norm(s): return re.sub(r'[^a-z0-9]','',s.lower())
def collect(o,ks):
    if isinstance(o,dict):
        for k,v in o.items():
            if k=="links": continue
            ks.add(k); collect(v,ks)
    elif isinstance(o,list):
        for it in o: collect(it,ks)
def restkeys(resource,q=""):
    url=BASE+resource+"?limit=1"+q
    req=urllib.request.Request(url,headers={"Accept":"application/json","Authorization":"Basic "+AUTH})
    try:
        with urllib.request.urlopen(req,timeout=60,context=ctx) as r: b=json.loads(r.read().decode())
    except Exception as e: return None,("ERR %s"%getattr(e,'code',e))
    it=b.get("items",[])
    if not it: return set(),"EMPTY"
    ks=set(); collect(it[0],ks); return ks,"OK"
TESTS=[
 ('RITE_PDSC_SUPPLIER_DETAILS','suppliers',''),
 ('RITE_PDSC_BUYER_DETAILS','procurementAgents',''),
 ('RITE_PDSC_EGP_ITEMS','itemsV2','&'+urllib.parse.urlencode({'q':"ItemNumber LIKE 'A%'"})),
 ('RITE_PDSC_EXP_TYPES','expenditureTypesLOV',''),
 ('RITE_PDSC_INV_ORG','inventoryOrganizationsLOV',''),
 ('RITE_PDSC_UNITS_OF_MEASURE','unitsOfMeasure',''),
 ('RITE_PDSC_PJF_PROJECTS_ALL','projects',''),
 ('RITE_PDSC_ORACLE_REQ_DETAILS','purchaseRequisitions','&expand=all'),
 ('RITE_PDSC_ORACLE_PO_DETAILS','purchaseOrders','&expand=all'),
 ('RITE_PDSC_ORACLE_REC_DETAILS','receivingReceiptRequests','&expand=all'),
]
def candidates(c):
    n=norm(c); s={n}
    for a,b in [('vendor','supplier'),('buyer','agent'),('ponumber','ordernumber'),
                ('receiptnum','receiptnumber'),('orgid','organizationid'),('reqamount','total'),
                ('reqbu','requisitioningbu'),('invorg','inventoryorganization')]:
        if a in n: s.add(n.replace(a,b))
    s.add(n.replace('code','')); s.add(n+'code'); s.add(n.replace('number','num')); s.add(n.replace('num','number'))
    return s
def classify(col,rest):
    if re.fullmatch(r'attribute\d+',col.lower()) or 'attribute' in col.lower(): return "FLEXFIELD (DFF expand)"
    if col.lower().endswith('_pk_id') or col.lower() in ('uid',) or col.lower().endswith('pk'): return "SURROGATE (drop)"
    cs=candidates(col)
    return "FOUND" if (cs & rest) else "REVIEW"
from openpyxl import Workbook
from openpyxl.styles import Font,PatternFill,Alignment
from openpyxl.utils import get_column_letter
wb=Workbook(); sm=wb.active; sm.title="Summary"
sm.append(["BIP/ATP table","REST resource","status","ATP cols","FOUND","FLEXFIELD","SURROGATE","REVIEW","% real coverage"])
det=wb.create_sheet("Detail"); det.append(["ATP table","ATP column","status","REST resource"])
summ=[]
for atp,res,q in TESTS:
    rk,st=restkeys(res,q)
    cols=[c['c'] for c in COLS.get(atp,[])]
    if rk is None:
        summ.append([atp,res,st,len(cols),0,0,0,len(cols),0]); 
        for c in cols: det.append([atp,c,"RESOURCE ERR",res])
        continue
    rn={norm(k) for k in rk}
    cnt={"FOUND":0,"FLEXFIELD (DFF expand)":0,"SURROGATE (drop)":0,"REVIEW":0}
    for c in cols:
        v=classify(c,rn); cnt[v]+=1; det.append([atp,c,v,res])
    real=cnt["FOUND"]; denom=len(cols)-cnt["SURROGATE (drop)"]-cnt["FLEXFIELD (DFF expand)"]
    pct=int(100*real/denom) if denom else 100
    summ.append([atp,res,st,len(cols),cnt["FOUND"],cnt["FLEXFIELD (DFF expand)"],cnt["SURROGATE (drop)"],cnt["REVIEW"],pct])
    print("%-30s %-26s found=%d flex=%d surr=%d review=%d  real=%d%%"%(atp,res,cnt["FOUND"],cnt["FLEXFIELD (DFF expand)"],cnt["SURROGATE (drop)"],cnt["REVIEW"],pct))
for r in summ: sm.append(r)
# style
for ws in (sm,det):
    for c in range(1,ws.max_column+1):
        ws.cell(1,c).font=Font(bold=True,color="FFFFFFFF"); ws.cell(1,c).fill=PatternFill("solid",fgColor="FF2E4D4F")
    ws.freeze_panes="A2"
for i,w in enumerate([30,26,9,9,8,11,12,9,14],1): sm.column_dimensions[get_column_letter(i)].width=w
for i,w in enumerate([30,28,22,26],1): det.column_dimensions[get_column_letter(i)].width=w
det.auto_filter.ref="A1:D%d"%det.max_row
wb.save(r"C:/Users/SaicharanVadlakonda/Downloads/ProcureRite_BIP_vs_REST_Coverage.xlsx")
print("SAVED coverage workbook")
