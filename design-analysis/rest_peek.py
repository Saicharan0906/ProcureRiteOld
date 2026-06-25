import json,os,base64,urllib.request,ssl
ctx=ssl.create_default_context(); ctx.check_hostname=False; ctx.verify_mode=ssl.CERT_NONE
BASE="https://fa-etao-dev20-saasfademo1.ds-fa.oraclepdemos.com/fscmRestApi/resources/11.13.18.05/"
AUTH=base64.b64encode((os.environ["FU"]+":"+os.environ["FP"]).encode()).decode()
def get(path):
    req=urllib.request.Request(BASE+path, headers={"Accept":"application/json","Authorization":"Basic "+AUTH})
    try:
        with urllib.request.urlopen(req,timeout=45,context=ctx) as r: return json.loads(r.read().decode())
    except Exception as e:
        try: return {"_err":e.code,"_body":e.read().decode()[:200]}
        except: return {"_err":str(e)}
def keys(path):
    b=get(path)
    if "_err" in b: return "ERR %s %s"%(b["_err"],b.get("_body","")[:120])
    it=b.get("items",[])
    return sorted(k for k in it[0].keys() if k!="links") if it else "EMPTY"
print("suppliers fields:", keys("suppliers?limit=1"))
print()
print("procurementAgents fields:", keys("procurementAgents?limit=1"))
print()
print("purchaseOrders header fields:", keys("purchaseOrders?limit=1"))
print()
print("itemsV2 try q:", keys("itemsV2?limit=1&q=ItemNumber LIKE 'A%'"))
print("itemsV2 try onlyData:", keys("itemsV2?limit=1&onlyData=true"))
print()
for asl in ["approvedSupplierListEntries","supplierAslEntries","approvedSuppliers"]:
    print(asl, "->", keys(asl+"?limit=1"))
