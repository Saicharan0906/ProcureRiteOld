# -*- coding: utf-8 -*-
import json,os,base64,urllib.request,urllib.parse,ssl
ctx=ssl.create_default_context(); ctx.check_hostname=False; ctx.verify_mode=ssl.CERT_NONE
B="https://fa-etao-dev20-saasfademo1.ds-fa.oraclepdemos.com/fscmRestApi/resources/11.13.18.05/"
A=base64.b64encode((os.environ["FU"]+":"+os.environ["FP"]).encode()).decode()
def collect(o,ks,p=""):
    if isinstance(o,dict):
        for k,v in o.items():
            if k=="links": continue
            if isinstance(v,(dict,list)): collect(v,ks,p+k+".")
            else: ks.add(p+k)
    elif isinstance(o,list):
        for it in o[:1]: collect(it,ks,p)
def fetch(path):
    req=urllib.request.Request(B+path,headers={"Accept":"application/json","Authorization":"Basic "+A})
    try:
        with urllib.request.urlopen(req,timeout=60,context=ctx) as r: b=json.loads(r.read().decode())
    except urllib.error.HTTPError as e: return None,"HTTP %s"%e.code
    except Exception as e: return None,"ERR %s"%e.__class__.__name__
    it=b.get("items",[])
    if not it: return [],"EMPTY"
    ks=set(); collect(it[0],ks); return sorted(ks),"OK"

cat=json.load(open('rest_catalog.json'))
cat={c['resource']:c for c in cat}
# fix itemsV2 with working finder + category expand
f,st=fetch("itemsV2?limit=1&"+urllib.parse.urlencode({"q":"ItemNumber='AS00100'"})+"&expand=ItemCategory")
cat['itemsV2'].update(fields=f or [],status=st,query="q=ItemNumber='...'&expand=ItemCategory")
# drop dead alternates
for dead in ['onhandQuantities','fundsBusinessUnits','requisitionProcessingRequests']:
    cat.pop(dead,None)
# on-hand canonical
cat['inventoryOnhandBalances']=dict(resource='inventoryOnhandBalances',query='needs org+item finder',
    purpose='Item on-hand', replaces='RITE_PDSC_ITEM_ONHAND', status='EXISTS (needs finder)', fields=[])
# gaps
GAPS=[
 ("approvedSupplierListEntries","RITE_PDSC_APPROVED_SUPPLIERS","No REST resource found on dev20 under tried names - confirm correct resource or keep via report/finder"),
 ("businessUnitsLOV","RITE_PDSC_FUN_BU_DETAILS","BU LOV resource name not found on dev20 - BU is available as an attribute on projects/PO; confirm dedicated LOV resource"),
 ("inventoryOnhandBalances","RITE_PDSC_ITEM_ONHAND","Resource exists but requires org+item query params (finder)"),
 ("itemsV2","RITE_PDSC_EGP_ITEMS","Requires a q= finder (e.g. ItemNumber='...'); cannot list all unfiltered"),
]
from openpyxl import Workbook
from openpyxl.styles import Font,PatternFill,Alignment,Border,Side
from openpyxl.utils import get_column_letter
TEAL="FF2E4D4F"; HF=Font(bold=True,color="FFFFFFFF"); FILL=PatternFill("solid",fgColor=TEAL)
WRAP=Alignment(vertical="top",wrap_text=True)
wb=Workbook()
# 1 REST_APIs
ws=wb.active; ws.title="REST_APIs"
ws.append(["#","REST resource","HTTP","Purpose","Replaces (BIP/ATP)","Status","# fields","Query / finder needed"])
order=['projects','suppliers','procurementAgents','itemsV2','expenditureTypesLOV','inventoryOrganizationsLOV',
 'currenciesLOV','unitsOfMeasure','purchasingLineTypesLOV','inventoryOnhandBalances','supplierNegotiationTemplates',
 'purchaseRequisitions','purchaseOrders','draftPurchaseOrders','receivingReceiptRequests','supplierNegotiations']
i=0
for r in order:
    c=cat.get(r)
    if not c: continue
    i+=1
    http="GET" if c['status']=='OK' or 'EXISTS' in c['status'] else "GET"
    ws.append([i,r,http,c['purpose'],c['replaces'],c['status'],len(c['fields']),c.get('query','').replace('&expand=all',' (expand=all)') or ('expand=all' if r in('purchaseRequisitions','purchaseOrders','draftPurchaseOrders','receivingReceiptRequests','projects') else '')])
# 2 Columns (full dump)
cw=wb.create_sheet("Columns")
cw.append(["REST resource","Attribute (incl. child paths)"])
for r in order:
    c=cat.get(r)
    if not c: continue
    for fld in c['fields']:
        cw.append([r,fld])
# 3 Gaps
gw=wb.create_sheet("Gaps_ToConfirm")
gw.append(["Resource / LOV","Replaces (BIP/ATP)","Issue / action"])
for a,b,note in GAPS: gw.append([a,b,note])
# style
for sh in (ws,cw,gw):
    for cc in range(1,sh.max_column+1):
        sh.cell(1,cc).font=HF; sh.cell(1,cc).fill=FILL; sh.cell(1,cc).alignment=WRAP
    sh.freeze_panes="A2"
    sh.auto_filter.ref="A1:%s%d"%(get_column_letter(sh.max_column),sh.max_row)
for i,w in enumerate([4,28,7,34,34,20,9,34],1): ws.column_dimensions[get_column_letter(i)].width=w
cw.column_dimensions["A"].width=28; cw.column_dimensions["B"].width=60
for i,w in enumerate([30,34,70],1): gw.column_dimensions[get_column_letter(i)].width=w
wb.save(r"C:/Users/SaicharanVadlakonda/Downloads/ProcureRite_REST_API_Catalog.xlsx")
tot=sum(len(cat[r]['fields']) for r in order if cat.get(r))
print("SAVED catalog. resources=%d  total columns=%d"%(len([r for r in order if cat.get(r)]),tot))
for r in order:
    if cat.get(r): print("  %-28s %-8s %d fields"%(r,cat[r]['status'],len(cat[r]['fields'])))
