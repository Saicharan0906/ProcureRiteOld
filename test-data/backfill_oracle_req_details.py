#!/usr/bin/env python3
"""
Backfill / persist a Requisition's line detail into RITE_PDSC_ORACLE_REQ_DETAILS — ORDS ONLY, no DB.

WHY: the Oracle Requisition view (getPDSCPRViewOnlyForm) joins
plan -> execute -> req_details (atp_req) -> RITE_PDSC_ORACLE_REQ_DETAILS (oracle_req) on
atp_req.ORACLE_REQUISITION_LINE_ID = oracle_req.REQUISITION_LINE_ID, scoped by plan.project_number.
That detail table was OIC-loaded; new-app reqs never land there. We persist from Fusion REST instead.

Writes through the SAME ORDS POST handler the app uses (PDSCOracleReqDetails) — needs NO database
password/user, only the ORDS base URL + Fusion REST creds. Mirrors
createRequisition.persistOracleReqDetails(); one-off backfill for reqs created before that existed.
The link table already stores ORACLE_REQUISITION_LINE_ID at create, so the join key matches.
No project/task lookup needed (the req view has no non-null filter gotcha; project scoping is the join).

Credentials/URLs from the environment (no secrets hard-coded):
  FA_USER / FA_PW            Fusion REST user (required)
  optional: FA_BASE, PDSC_ORDS_BASE  (dev defaults below)

Usage:  python backfill_oracle_req_details.py 204174
"""
import os, sys, json, base64, urllib.request, urllib.parse

FA = os.environ.get("FA_BASE", "https://fa-etao-dev20-saasfademo1.ds-fa.oraclepdemos.com/fscmRestApi/resources/11.13.18.05")
FA_USER, FA_PW = os.environ.get("FA_USER", ""), os.environ.get("FA_PW", "")
ORDS = os.environ.get("PDSC_ORDS_BASE", "http://129.158.228.138:8080/ords/pdsc/PDSC")

# All columns the PDSCOracleReqDetails ORDS handler binds (any omitted -> NULL).
REQ_COLS = [
    "req_pk_id", "requisition_header_id", "requisition_line_id", "requisition_number",
    "document_status", "line_status", "description", "created_by", "creation_date", "submission_date",
    "category_name", "line_type", "line_number", "item_number", "item_description", "item_id",
    "uom_code", "unit_price", "quantity", "currency_code", "currency_unit_price", "rate_type",
    "rate_date", "rate", "need_by_date", "distribution_amount", "distribution_number",
    "charge_account", "deliver_to_location",
]


def fa_get(path):
    req = urllib.request.Request(FA + path)
    req.add_header("Authorization", "Basic " + base64.b64encode(f"{FA_USER}:{FA_PW}".encode()).decode())
    req.add_header("Accept", "application/json")
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode())


def ords_post(handler, body):
    req = urllib.request.Request(ORDS + "/" + handler, data=json.dumps(body).encode(), method="POST")
    req.add_header("Content-Type", "application/json")
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.status


def dp(v):
    return v.split("T")[0] if isinstance(v, str) and "T" in v else v


def kids(x):
    return (x.get("items", []) if isinstance(x, dict) else x) or []


def main():
    rq = sys.argv[1] if len(sys.argv) > 1 else "204174"
    q = urllib.parse.quote(f"Requisition={rq}")
    data = fa_get(f"/purchaseRequisitions?q={q}&onlyData=true&expand=lines,lines.distributions&limit=1")
    items = data.get("items", [])
    if not items:
        print(f"No Fusion requisition found for {rq}")
        return
    h = items[0]
    posted = 0
    for l in kids(h.get("lines")):
        d = (kids(l.get("distributions")) or [{}])[0]
        row = {
            "req_pk_id": f"{h.get('RequisitionHeaderId')}{l.get('RequisitionLineId')}",
            "requisition_header_id": h.get("RequisitionHeaderId"),
            "requisition_line_id": l.get("RequisitionLineId"),       # JOIN KEY
            "requisition_number": h.get("Requisition"),
            "document_status": h.get("DocumentStatus"), "line_status": h.get("DocumentStatus"),
            "description": h.get("Description"), "created_by": h.get("CreatedBy"),
            "creation_date": dp(h.get("CreationDate")), "submission_date": dp(h.get("SubmittedDate")),
            "category_name": l.get("CategoryName"), "line_type": l.get("LineType"),
            "line_number": l.get("LineNumber"), "item_number": l.get("Item"),
            "item_description": l.get("ItemDescription"), "item_id": l.get("ItemId"),
            "uom_code": l.get("UOMCode"), "unit_price": l.get("UnitPrice"), "quantity": l.get("Quantity"),
            "currency_code": l.get("CurrencyCode"), "currency_unit_price": l.get("Price"),
            "rate_type": l.get("UserConversionRateType") or l.get("ConversionRateType"),
            "rate_date": dp(l.get("ConversionRateDate")), "rate": l.get("ConversionRate"),
            "need_by_date": dp(l.get("RequestedDeliveryDate") or d.get("RequestedDeliveryDate")),
            "distribution_amount": d.get("Amount"), "distribution_number": d.get("DistributionNumber"),
            "charge_account": d.get("ChargeAccount"), "deliver_to_location": l.get("DeliverToLocation"),
        }
        body = {k: row.get(k) for k in REQ_COLS}
        ords_post("PDSCOracleReqDetails", body)
        posted += 1
    print(f"Req {rq}: posted {posted} line(s) via ORDS PDSCOracleReqDetails (no DB connection)")


if __name__ == "__main__":
    main()
