# -*- coding: utf-8 -*-
import json, urllib.request, ssl
ctx = ssl.create_default_context(); ctx.check_hostname=False; ctx.verify_mode=ssl.CERT_NONE
BASE="https://fa-etao-dev20-saasfademo1.ds-fa.oraclepdemos.com/fscmRestApi/resources/11.13.18.05/"
d=json.load(open('schema.json')); COLS=d['cols']

def fields(resource, q=""):
    url=BASE+resource+"?limit=1"+q
    try:
        req=urllib.request.Request(url, headers={"Accept":"application/json"})
        with urllib.request.urlopen(req, timeout=30, context=ctx) as r:
            body=json.loads(r.read().decode())
        items=body.get("items",[])
        if not items: return ("EMPTY", [])
        keys=[k for k in items[0].keys() if k not in ("links",)]
        return ("OK", keys)
    except Exception as e:
        return ("ERR:"+e.__class__.__name__+":"+str(getattr(e,'code',''))[:3], [])

def norm(s): return s.replace("_","").replace(" ","").lower()

# (atp_table, resource, query)
TESTS=[
 ('RITE_PDSC_CURRENCY_CODE','currenciesLOV',''),
 ('RITE_PDSC_SUPPLIER_DETAILS','suppliers',''),
 ('RITE_PDSC_EGP_ITEMS','itemsV2',''),
 ('RITE_PDSC_EXP_TYPES','expenditureTypesLOV',''),
 ('RITE_PDSC_INV_ORG','inventoryOrganizationsLOV',''),
 ('RITE_PDSC_UNITS_OF_MEASURE','unitsOfMeasure',''),
 ('RITE_PDSC_BUYER_DETAILS','procurementAgents',''),
 ('RITE_PDSC_PJF_PROJECTS_ALL','projects',''),
 ('RITE_PDSC_ORACLE_REQ_DETAILS','purchaseRequisitions',''),
 ('RITE_PDSC_ORACLE_PO_DETAILS','purchaseOrders',''),
 ('RITE_PDSC_ORACLE_REC_DETAILS','receivingReceiptRequests',''),
]
out={}
for atp,res,q in TESTS:
    status,keys=fields(res,q)
    atpcols=[c['c'] for c in COLS.get(atp,[])]
    nk={norm(k) for k in keys}
    matched=[c for c in atpcols if norm(c) in nk]
    missing=[c for c in atpcols if norm(c) not in nk]
    out[atp]=(res,status,len(keys),len(atpcols),len(matched),missing)
    print("== %s -> %s [%s] restFields=%d atpCols=%d matched=%d"%(atp,res,status,len(keys),len(atpcols),len(matched)))
    if status=="OK":
        print("   MISSING (%d): %s"%(len(missing), ", ".join(missing[:25]) + (" ..." if len(missing)>25 else "")))
json.dump({k:[v[0],v[1],v[2],v[3],v[4],v[5]] for k,v in out.items()}, open('rest_verify.json','w'))
