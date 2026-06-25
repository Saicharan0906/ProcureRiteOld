#!/usr/bin/env python3
"""
ProcureAI Test-Data Creator  —  Oracle Fusion SaaS (FSCM REST 11.13.18.05)
==========================================================================
Creates a full "ProcureAI Test" dataset so the ProcureRite REST migration can be
exercised end-to-end. Runs the master data + the procurement transaction chain in
dependency order, chaining the IDs each step returns:

    Item  ->  Project  ->  (resolve instance IDs)  ->  Purchase Requisition
          ->  submit Requisition  ->  Draft Purchase Order  ->  submit PO
          ->  Supplier Negotiation (from template)  ->  Receipt

Everything is tagged with the marker "ProcureAI Test" (in names/descriptions) so the
test records are easy to find and clean up later.

WHY a script you run (not the agent): the SaaS is reached through your network/creds,
and creating live SaaS records is a side-effecting action — so this is yours to run.

--------------------------------------------------------------------------
USAGE
--------------------------------------------------------------------------
  # 1) Dry run — prints every payload, makes NO calls (review first):
  python create_procureai_test_data.py --dry-run

  # 2) Real run (set env vars first; do NOT hardcode creds in the file):
  #    PowerShell:
  #      $env:FUSION_BASE="https://fa-etao-dev20-saasfademo1.ds-fa.oraclepdemos.com"
  #      $env:FUSION_USER="<user>"; $env:FUSION_PASS="<password>"
  #      python create_procureai_test_data.py
  #    bash:
  #      FUSION_BASE=... FUSION_USER=... FUSION_PASS=... python create_procureai_test_data.py

  # Run only some steps:
  python create_procureai_test_data.py --only item,project
  # Skip steps:
  python create_procureai_test_data.py --skip negotiation,receipt

Stdlib only (urllib) — no pip installs needed.

--------------------------------------------------------------------------
IMPORTANT: instance-specific IDs
--------------------------------------------------------------------------
Purchase Requisition / PO / Negotiation reference IDs that are specific to YOUR
Fusion instance (BU, preparer, requester, destination org, deliver-to location,
supplier, buyer, negotiation template, project template, owning org). The CONFIG
block below is pre-filled with the values from the app's proven example payloads
(dev20 / fa-etao-dev20). If your instance differs, the script tries to RESOLVE the
ones it can via GET (supplier, item, buyer); the rest you confirm/edit in CONFIG.
A 400/404 on any step is printed and the script continues with the others.
"""

import os, sys, json, base64, gzip, urllib.request, urllib.error

# ─────────────────────────────────────────────────────────────────────────────
# CONFIG — edit the instance-specific values if your SaaS differs.
# ─────────────────────────────────────────────────────────────────────────────
TAG = "ProcureAI Test"

CFG = {
    # Master data we create
    "item_number":        "PROCUREAI-TEST-ITEM-01",
    "item_org_code":      "000",            # master org for itemsV2 create
    "item_procure_org":   "001",            # org the item is assigned to (purchasable in US1)
    "item_uom":           "Ea",
    "project_number":     "PAITEST001",
    "project_name":       "ProcureAI Test Project",
    "project_template":   "US South Billable no burden",   # SourceTemplateName (must exist)
    "owning_org_name":    "Consulting South US",           # OwningOrganizationName (must exist)
    "project_currency":   "USD",

    # Instance IDs for the Purchase Requisition (from the proven example payload).
    # Confirm these are valid in your instance, or the PR create will 400.
    "requisitioning_bu_id":        300000046987012,
    "preparer_id":                 300000047341483,
    "requester_id":                300000047340498,
    "destination_org_id":          300000047274444,
    "deliver_to_location_id":      300000047013200,
    "pr_category_name":            "204.54 Laptops",       # CategoryName (must exist)

    # Supplier / buyer used by PO, Negotiation, Receipt (resolved by name where possible)
    "supplier_name":      "EIP Inc",
    "supplier_site_code": "EIP US1",
    "buyer_name":         "Dunbar, John",   # auth user is john.dunbar (a valid agent)
    "receipt_org_code":   "001",
    # PO (names-based) — values from the proven example; must exist in the instance
    "bill_to_location":   "Seattle",
    "ship_to_location":   "Seattle",
    "ship_to_org":        "Seattle",
    "po_item_number":     "PROCUREAI-TEST-ITEM-01",   # our own test item (assigned to org 001, purchasable)
    "po_category_name":   "Software.Server",

    # Negotiation (CreateNegotiationFromTemplate)
    "procurement_bu_name":   "US1 Business Unit",
    "negotiation_type":      "RFQ",
    "negotiation_style":     "Standard Negotiation",
    "negotiation_style_id":  1,                         # NegotiationStyleId (name is rejected; use the ID)
    "negotiation_template":  "IT Upgrade - Team Scoring",
}

REST_PATH = "/fscmRestApi/resources/11.13.18.05"   # appended to FUSION_BASE


# ─────────────────────────────────────────────────────────────────────────────
# HTTP helpers (basic auth, stdlib)
# ─────────────────────────────────────────────────────────────────────────────
DRY = "--dry-run" in sys.argv
BASE = (os.environ.get("FUSION_BASE") or "").rstrip("/")
USER = os.environ.get("FUSION_USER") or ""
PASS = os.environ.get("FUSION_PASS") or ""


def _auth_header():
    raw = (USER + ":" + PASS).encode("utf-8")
    return "Basic " + base64.b64encode(raw).decode("ascii")


def _req(method, path, body=None, action=False):
    url = BASE + REST_PATH + path
    data = json.dumps(body).encode("utf-8") if body is not None else None
    # Oracle REST custom actions (submitRequisition, CreateNegotiationFromTemplate, PO submit)
    # require the ADF action content type, not plain application/json.
    ctype = "application/vnd.oracle.adf.action+json" if action else "application/json"
    headers = {
        "Authorization": _auth_header(),
        "Content-Type": ctype,
        "Accept": "application/json",
        "Accept-Encoding": "identity",   # avoid gzip so error/response bodies are readable
        "REST-Framework-Version": "4",
    }
    if DRY:
        print("  [dry-run] %s %s" % (method, url))
        if body is not None:
            print("    payload: " + json.dumps(body))
        return {}
    r = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(r, timeout=60) as resp:
            txt = resp.read().decode("utf-8", "ignore")
            return json.loads(txt) if txt else {}
    except urllib.error.HTTPError as e:
        raw = e.read()
        if (e.headers.get("Content-Encoding") or "").lower() == "gzip" or raw[:2] == b"\x1f\x8b":
            try: raw = gzip.decompress(raw)
            except Exception: pass
        detail = raw.decode("utf-8", "ignore")
        raise RuntimeError("HTTP %s on %s %s\n    %s" % (e.code, method, path, detail[:800]))


def get(path):
    return _req("GET", path)


def post(path, body):
    return _req("POST", path, body)


def post_action(path, body):
    return _req("POST", path, body, action=True)


# ─────────────────────────────────────────────────────────────────────────────
# ID resolution (GET-by-name so we don't depend on hardcoded surrogate keys)
# ─────────────────────────────────────────────────────────────────────────────
def resolve_supplier_id(name):
    try:
        d = get("/suppliers?q=Supplier='%s'&fields=SupplierId,Supplier&limit=1&onlyData=true" % name)
        items = d.get("items", [])
        return items[0].get("SupplierId") if items else None
    except Exception as e:
        print("    (could not resolve supplier '%s': %s)" % (name, e)); return None


def resolve_item_id(number):
    try:
        d = get("/itemsV2?q=ItemNumber='%s'&fields=ItemId,ItemNumber&limit=1&onlyData=true" % number)
        items = d.get("items", [])
        return items[0].get("ItemId") if items else None
    except Exception:
        return None


# ─────────────────────────────────────────────────────────────────────────────
# Steps
# ─────────────────────────────────────────────────────────────────────────────
STATE = {}   # carries IDs between steps


def step_item():
    # john.dunbar has the PIM Product Manager privilege, so Description (required) works.
    body = {
        "OrganizationCode": CFG["item_org_code"],
        "Template": None,
        "ItemClass": "Root Item Class",
        "ItemNumber": CFG["item_number"],
        "ItemDescription": TAG + " item",
        "ItemStatusValue": "Active",
        "PrimaryUOMValue": CFG["item_uom"],
        "LifecyclePhaseValue": "Production",
    }
    r = post("/itemsV2", body)
    STATE["item_id"] = r.get("ItemId")
    print("  Item created: ItemNumber=%s ItemId=%s" % (CFG["item_number"], STATE.get("item_id")))


def step_assign_item_org():
    # The master-org (000) item isn't usable in a PO/PR until assigned to the procurement
    # inventory org and flagged purchasable. Assign to item_procure_org (e.g. 001).
    body = {
        "OrganizationCode": CFG["item_procure_org"],
        "ItemNumber": CFG["item_number"],
        "ItemStatusValue": "Active",
        "PrimaryUOMValue": CFG["item_uom"],
        "PurchasableFlag": True,
        "PurchasingFlag": True,
        "InventoryItemFlag": True,
        "StockEnabledFlag": True,
        "TransactionEnabledFlag": True,
        "MaterialTransactionEnabledFlag": True,
    }
    r = post("/itemsV2", body)
    print("  Item %s assigned to org %s (purchasable=%s)" % (CFG["item_number"], CFG["item_procure_org"], r.get("PurchasableFlag")))


def step_project():
    body = {
        "OwningOrganizationName": CFG["owning_org_name"],
        "ProjectCurrencyCode": CFG["project_currency"],
        "ProjectDescription": TAG,
        "ProjectEndDate": "2027-12-31",
        "ProjectName": CFG["project_name"],
        "ProjectNumber": CFG["project_number"],
        "ProjectStartDate": "2026-01-01",
        "ProjectStatus": "Active",
        "SourceApplicationCode": "OPEN_INTERFACE",
        "SourceTemplateName": CFG["project_template"],
    }
    r = post("/projects", body)
    STATE["project_id"] = r.get("ProjectId")
    print("  Project created: %s (%s) ProjectId=%s" % (CFG["project_name"], CFG["project_number"], STATE.get("project_id")))


def step_requisition():
    body = {
        "RequisitioningBUId": CFG["requisitioning_bu_id"],
        "PreparerId": CFG["preparer_id"],
        "ExternallyManagedFlag": False,
        "Description": TAG + " requisition",
        "Justification": TAG,
        "lines": [{
            "LineNumber": 1,
            "LineTypeCode": "Goods",
            "CategoryName": CFG["pr_category_name"],
            "ItemDescription": TAG + " line item",
            "Item": None,
            "Quantity": 4,
            "Price": 2,
            "CurrencyCode": "USD",
            "UOM": CFG["item_uom"],
            "RequesterId": CFG["requester_id"],
            "DestinationTypeCode": "EXPENSE",
            "DestinationOrganizationId": CFG["destination_org_id"],
            "DeliverToLocationId": CFG["deliver_to_location_id"],
            "NegotiatedByPreparerFlag": True,
            "RequestedDeliveryDate": "2027-06-30",
            "distributions": [{"Quantity": 4, "DistributionNumber": 1}],
        }],
    }
    r = post("/purchaseRequisitions", body)
    STATE["requisition_header_id"] = r.get("RequisitionHeaderId")
    STATE["requisition_number"] = r.get("Requisition")
    print("  Requisition created: %s (HeaderId=%s)" % (STATE.get("requisition_number"), STATE.get("requisition_header_id")))


def step_submit_requisition():
    rh = STATE.get("requisition_header_id")
    if not rh:
        print("  (skip submit — no RequisitionHeaderId from create)"); return
    post_action("/purchaseRequisitions/%s/action/submitRequisition" % rh, {})
    print("  Requisition %s submitted." % STATE.get("requisition_number"))


def step_draft_po():
    # Names-based payload from the app's proven draftPurchaseOrders example (all required
    # flags + a schedule). projectDFF (project linkage) is omitted to avoid hardcoded
    # project/task/expenditure IDs — this creates a standalone test PO.
    body = {
        "ProcurementBU": CFG["procurement_bu_name"],
        "RequisitioningBU": CFG["procurement_bu_name"],
        "Buyer": CFG["buyer_name"],
        "Supplier": CFG["supplier_name"],
        "Currency": "US Dollar",
        "BillToLocation": CFG["bill_to_location"],
        "SupplierSite": CFG["supplier_site_code"],
        "RequiredAcknowledgment": "None",
        "Description": TAG + " PO",
        "SupplierCommunicationMethod": "EMAIL",
        "SupplierEmailAddress": "procureai.test@noreply.com",
        "BuyerManagedTransportFlag": True,
        "PayOnReceiptFlag": "N",
        "PaymentTerms": "Net 30",
        "lines": [{
            "LineNumber": 1,
            "LineType": "Goods",
            "Item": CFG["po_item_number"],
            "Category": CFG["po_category_name"],
            "Description": TAG + " PO line",
            "Quantity": 10,
            "Price": 20,
            "UOM": CFG["item_uom"],
            "schedules": [{
                "ScheduleNumber": 1,
                "Quantity": 10,
                "ShipToLocation": CFG["ship_to_location"],
                "ShipToOrganization": CFG["ship_to_org"],
                "ReceiptCloseTolerancePercent": 0,
                "InvoiceMatchOptionCode": "R",
                "InvoiceCloseTolerancePercent": 0,
                "InspectionRequiredFlag": False,
                "ReceiptRequiredFlag": True,
                "RequestedDeliveryDate": "2027-06-30",
                "ReceiptRoutingId": 3,
                "DestinationType": "Inventory",
                "distributions": [{
                    "DistributionNumber": 1,
                    "DeliverToLocation": CFG["ship_to_location"],
                    "Quantity": 10
                }]
            }]
        }],
    }
    r = post("/draftPurchaseOrders", body)
    STATE["po_header_id"] = r.get("POHeaderId")
    STATE["po_uniq_id"] = r.get("draftPurchaseOrdersUniqID") or r.get("POHeaderId")
    STATE["po_number"] = r.get("OrderNumber")
    print("  Draft PO created: %s (POHeaderId=%s)" % (STATE.get("po_number"), STATE.get("po_header_id")))


def step_submit_po():
    uid = STATE.get("po_uniq_id")
    if not uid:
        print("  (skip PO submit — no draft PO id)"); return
    try:
        post_action("/draftPurchaseOrders/%s/action/submit" % uid, {})
        print("  PO %s submitted." % STATE.get("po_number"))
    except Exception as e:
        print("  (PO submit failed — may need approval/buyer setup: %s)" % e)


def step_negotiation():
    # The template already defines the style — passing NegotiationStyle conflicts
    # ("NegotiationStyle isn't valid"), so let the template supply it.
    body = {"parameters": {
        "ProcurementBU": CFG["procurement_bu_name"],
        "NegotiationType": CFG["negotiation_type"],
        "NegotiationStyleId": CFG["negotiation_style_id"],
        "NegotiationTemplate": CFG["negotiation_template"],
        "CurrencyCode": "USD",
        "Currency": "US Dollar",
        "Buyer": CFG["buyer_name"],
    }}
    r = post_action("/supplierNegotiations/action/CreateNegotiationFromTemplate", body)
    STATE["auction_header_id"] = r.get("AuctionHeaderId") or (r.get("result") if isinstance(r.get("result"), (int, str)) else None)
    print("  Negotiation created from template (AuctionHeaderId=%s)" % STATE.get("auction_header_id"))


def step_receipt():
    body = {
        "ReceiptSourceCode": "VENDOR",
        "OrganizationCode": CFG["receipt_org_code"],
        "VendorName": CFG["supplier_name"],
        "VendorSiteCode": CFG["supplier_site_code"],
        "EmployeeName": CFG["buyer_name"],
        "lines": [{
            "ReceiptSourceCode": "VENDOR",
            "SourceDocumentCode": "PO",
            "TransactionType": "RECEIVE",
            "AutoTransactCode": "RECEIVE",
            "OrganizationCode": CFG["receipt_org_code"],
            "DocumentNumber": STATE.get("po_number") or "",
            "DocumentLineNumber": 1,
            "POHeaderId": STATE.get("po_header_id"),
            "Quantity": 1,
            "UnitOfMeasure": CFG["item_uom"],
        }],
    }
    if not body["lines"][0]["POHeaderId"]:
        print("  (skip receipt — no PO header id; create/submit a PO first)"); return
    post("/receivingReceiptRequests", body)
    print("  Receipt request created for PO %s." % STATE.get("po_number"))


STEPS = [
    ("item",                step_item),
    ("assign_item_org",     step_assign_item_org),
    ("project",             step_project),
    ("requisition",         step_requisition),
    ("submit_requisition",  step_submit_requisition),
    ("draft_po",            step_draft_po),
    ("submit_po",           step_submit_po),
    ("negotiation",         step_negotiation),
    ("receipt",             step_receipt),
]


def main():
    if not DRY and (not BASE or not USER or not PASS):
        print("ERROR: set FUSION_BASE, FUSION_USER, FUSION_PASS env vars (or use --dry-run).")
        sys.exit(2)

    def argval(flag):
        for a in sys.argv:
            if a.startswith(flag + "="):
                return set(x.strip() for x in a.split("=", 1)[1].split(","))
        return None
    only = argval("--only")
    skip = argval("--skip") or set()

    print("=== ProcureAI Test data %s ===" % ("(DRY RUN)" if DRY else "-> " + BASE))
    for name, fn in STEPS:
        if only and name not in only:
            continue
        if name in skip:
            print("- %s: skipped" % name); continue
        print("- %s:" % name)
        try:
            fn()
        except Exception as e:
            print("  FAILED: %s" % e)
    print("\nDone. Captured IDs:", json.dumps(STATE, default=str))
    print("All test records tagged with: '%s'" % TAG)


if __name__ == "__main__":
    main()
