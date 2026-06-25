import json,os,base64,urllib.request,urllib.parse,ssl
ctx=ssl.create_default_context(); ctx.check_hostname=False; ctx.verify_mode=ssl.CERT_NONE
B="https://fa-etao-dev20-saasfademo1.ds-fa.oraclepdemos.com/fscmRestApi/resources/11.13.18.05/"
A=base64.b64encode((os.environ["FU"]+":"+os.environ["FP"]).encode()).decode()
def t(path):
    req=urllib.request.Request(B+path,headers={"Accept":"application/json","Authorization":"Basic "+A})
    try:
        with urllib.request.urlopen(req,timeout=45,context=ctx) as r:
            b=json.loads(r.read().decode()); it=b.get("items",[])
            n=len([k for k in it[0] if k!="links"]) if it else 0
            return "OK fields=%d"%n
    except urllib.error.HTTPError as e:
        try: msg=json.loads(e.read().decode()).get("detail","")[:90]
        except: msg=""
        return "HTTP %s %s"%(e.code,msg)
    except Exception as e: return "ERR "+e.__class__.__name__
print("itemsV2 exact q:", t("itemsV2?limit=1&"+urllib.parse.urlencode({"q":"ItemNumber='AS00100'"})))
print("itemsV2 finder:", t("itemsV2?limit=1&onlyData=true&"+urllib.parse.urlencode({"q":"OrganizationCode=V1"})))
for r in ["itemOnhandQuantities","onHandQuantities","inventoryOnhandBalances","itemOnHandQuantities","onhandDetails"]:
    print(r,":",t(r+"?limit=1"))
for r in ["approvedSupplierList","approvedSupplierListEntries","purchasingApprovedSuppliers","supplierAvailableLists"]:
    print(r,":",t(r+"?limit=1"))
for r in ["businessUnits","fundsBusinessUnits","businessUnitsLOV","fscmBusinessUnits"]:
    print(r,":",t(r+"?limit=1"))
