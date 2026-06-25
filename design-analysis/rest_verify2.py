# -*- coding: utf-8 -*-
import json, os, base64, urllib.request, ssl
ctx=ssl.create_default_context(); ctx.check_hostname=False; ctx.verify_mode=ssl.CERT_NONE
BASE="https://fa-etao-dev20-saasfademo1.ds-fa.oraclepdemos.com/fscmRestApi/resources/11.13.18.05/"
AUTH=base64.b64encode((os.environ["FU"]+":"+os.environ["FP"]).encode()).decode()
d=json.load(open('schema.json')); COLS=d['cols']
def norm(s): return s.replace("_","").replace(" ","").lower()
def collect(o,ks):
    if isinstance(o,dict):
        for k,v in o.items():
            if k=="links": continue
            ks.add(k); collect(v,ks)
    elif isinstance(o,list):
        for it in o: collect(it,ks)
def get(resource,q):
    url=BASE+resource+"?limit=1"+q
    req=urllib.request.Request(url, headers={"Accept":"application/json","Authorization":"Basic "+AUTH})
    try:
        with urllib.request.urlopen(req,timeout=45,context=ctx) as r:
            body=json.loads(r.read().decode())
    except Exception as e:
        return ("ERR:%s:%s"%(e.__class__.__name__,getattr(e,'code','')), set())
    items=body.get("items",[])
    if not items: return ("EMPTY",set())
    ks=set(); collect(items[0],ks); return ("OK",ks)
TESTS=[
 ('RITE_PDSC_SUPPLIER_DETAILS','suppliers',''),
 ('RITE_PDSC_BUYER_DETAILS','procurementAgents',''),
 ('RITE_PDSC_EGP_ITEMS','itemsV2',''),
 ('RITE_PDSC_EXP_TYPES','expenditureTypesLOV',''),
 ('RITE_PDSC_INV_ORG','inventoryOrganizationsLOV',''),
 ('RITE_PDSC_UNITS_OF_MEASURE','unitsOfMeasure',''),
 ('RITE_PDSC_PJF_PROJECTS_ALL','projects',''),
 ('RITE_PDSC_APPROVED_SUPPLIERS','approvedSupplierListEntries',''),
 ('RITE_PDSC_ORACLE_REQ_DETAILS','purchaseRequisitions','&expand=all'),
 ('RITE_PDSC_ORACLE_PO_DETAILS','purchaseOrders','&expand=all'),
 ('RITE_PDSC_ORACLE_REC_DETAILS','receivingReceiptRequests','&expand=all'),
]
res={}
for atp,r,q in TESTS:
    st,ks=get(r,q)
    cols=[c['c'] for c in COLS.get(atp,[])]
    nk={norm(k) for k in ks}
    matched=[c for c in cols if norm(c) in nk]; missing=[c for c in cols if norm(c) not in nk]
    res[atp]=dict(resource=r,status=st,restFields=len(ks),atpCols=len(cols),matched=len(matched),missing=missing)
    pct=int(100*len(matched)/len(cols)) if cols else 0
    print("== %-30s -> %-26s [%s] rest=%d atp=%d MATCHED=%d (%d%%)"%(atp,r,st,len(ks),len(cols),len(matched),pct))
    if st=="OK" and missing: print("   missing(%d): %s"%(len(missing),", ".join(missing[:20])+(" ..." if len(missing)>20 else "")))
json.dump(res,open('rest_verify2.json','w'),default=str)
