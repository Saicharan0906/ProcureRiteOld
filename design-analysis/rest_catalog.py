# -*- coding: utf-8 -*-
import json,os,base64,urllib.request,urllib.parse,ssl,re
ctx=ssl.create_default_context(); ctx.check_hostname=False; ctx.verify_mode=ssl.CERT_NONE
BASE="https://fa-etao-dev20-saasfademo1.ds-fa.oraclepdemos.com/fscmRestApi/resources/11.13.18.05/"
AUTH=base64.b64encode((os.environ["FU"]+":"+os.environ["FP"]).encode()).decode()
def collect(o,ks,prefix=""):
    if isinstance(o,dict):
        for k,v in o.items():
            if k=="links": continue
            if isinstance(v,(dict,list)): collect(v,ks,prefix+k+".")
            else: ks.add(prefix+k)
    elif isinstance(o,list):
        for it in o[:1]: collect(it,ks,prefix)
def fetch(resource,q=""):
    url=BASE+resource+"?limit=1"+q
    req=urllib.request.Request(url,headers={"Accept":"application/json","Authorization":"Basic "+AUTH})
    try:
        with urllib.request.urlopen(req,timeout=60,context=ctx) as r: b=json.loads(r.read().decode())
    except urllib.error.HTTPError as e: return None,"HTTP %s"%e.code
    except Exception as e: return None,"ERR %s"%e.__class__.__name__
    it=b.get("items",[])
    if not it: return [], "EMPTY"
    ks=set(); collect(it[0],ks); return sorted(ks),"OK"

ITEMQ="&"+urllib.parse.urlencode({"q":"ItemNumber LIKE 'A%'"})
# resource, query, purpose, replaces
RES=[
 ("projects","&expand=all","Project header + tasks","RITE_PDSC_PJF_PROJECTS_ALL / PROJECT_DETAILS / PROJ_TASKS"),
 ("suppliers","","Supplier master","RITE_PDSC_SUPPLIER_DETAILS"),
 ("procurementAgents","","Buyer / agent","RITE_PDSC_BUYER_DETAILS"),
 ("itemsV2",ITEMQ,"Item master","RITE_PDSC_EGP_ITEMS / EGP_ITEM_CAT"),
 ("expenditureTypesLOV","","Expenditure types","RITE_PDSC_EXP_TYPES"),
 ("inventoryOrganizationsLOV","","Inventory orgs","RITE_PDSC_INV_ORG"),
 ("currenciesLOV","","Currencies","RITE_PDSC_CURRENCY_CODE"),
 ("unitsOfMeasure","","UOM","RITE_PDSC_UNITS_OF_MEASURE"),
 ("purchasingLineTypesLOV","","Line types","(line type LOV)"),
 ("purchaseRequisitions","&expand=all","Requisition + lines + distributions","RITE_PDSC_ORACLE_REQ_DETAILS"),
 ("purchaseOrders","&expand=all","PO + lines + schedules + distributions","RITE_PDSC_ORACLE_PO_DETAILS"),
 ("draftPurchaseOrders","&expand=all","Draft PO (create)","(PO create)"),
 ("receivingReceiptRequests","&expand=all","Receipt request + lines","RITE_PDSC_ORACLE_REC_DETAILS"),
 ("supplierNegotiations","","Negotiation / RFQ","(negotiation)"),
 ("requisitionProcessingRequests","","PR->PO processing","(execution)"),
 # uncertain names - try variants
 ("itemQuantitiesOnHand","","Item on-hand","RITE_PDSC_ITEM_ONHAND"),
 ("onhandQuantities","","Item on-hand (alt)","RITE_PDSC_ITEM_ONHAND"),
 ("approvedSupplierListEntries","","Approved supplier list","RITE_PDSC_APPROVED_SUPPLIERS"),
 ("supplierNegotiationTemplates","","Negotiation templates","RITE_PDSC_NEGOTIATION_TEMPLATES"),
 ("businessUnitsLOV","","Business units","RITE_PDSC_FUN_BU_DETAILS"),
 ("fundsBusinessUnits","","Business units (alt)","RITE_PDSC_FUN_BU_DETAILS"),
]
out=[]
for res,q,purpose,repl in RES:
    fields,st=fetch(res,q)
    out.append(dict(resource=res,query=q,purpose=purpose,replaces=repl,status=st,fields=fields or []))
    print("%-32s %-7s fields=%s"%(res,st,len(fields) if fields is not None else 0))
json.dump(out,open('rest_catalog.json','w'))
print("DONE")
