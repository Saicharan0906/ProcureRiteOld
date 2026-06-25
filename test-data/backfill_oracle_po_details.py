#!/usr/bin/env python3
"""
Backfill / persist a PO's line detail into RITE_PDSC_ORACLE_PO_DETAILS — ORDS ONLY, no DB connection.

WHY: the Cost Tracker (getPDSCCostTracker) and Oracle PO view (getPDSCPOViewOnlyForm) join
plan -> execute -> po_details (atp_po) -> RITE_PDSC_ORACLE_PO_DETAILS (oracle_po) on po_number.
That detail table used to be loaded by the (removed) OIC ERP sync, so POs created in the new app
never land there. This persists the rows ourselves from the source of truth (Fusion REST).

It writes through the SAME ORDS POST handler the app uses (PDSCOraclePODetails) — so it needs NO
database password/user, only the ORDS base URL + Fusion REST creds. Mirrors
createPurchaseOrder.persistOraclePoDetails(); this is the one-off backfill for docs created before
that write-through existed (new docs self-persist on create).

Credentials/URLs from the environment (no secrets hard-coded):
  FA_USER / FA_PW            Fusion REST user (required)
  optional: FA_BASE, PDSC_ORDS_BASE  (dev defaults below)
  optional: PR_TASK_NAME, PR_OWNING_ORG  (non-null placeholders for the Cost Tracker filter cols;
            these columns are filter-only, NOT displayed — the pages show the plan-join task/org)

Usage:  python backfill_oracle_po_details.py US165341 [PROJECT_NUMBER]
"""
import os, sys, json, base64, urllib.request, urllib.parse

FA = os.environ.get("FA_BASE", "https://fa-etao-dev20-saasfademo1.ds-fa.oraclepdemos.com/fscmRestApi/resources/11.13.18.05")
FA_USER, FA_PW = os.environ.get("FA_USER", ""), os.environ.get("FA_PW", "")
ORDS = os.environ.get("PDSC_ORDS_BASE", "http://129.158.228.138:8080/ords/pdsc/PDSC")

# All columns the PDSCOraclePODetails ORDS handler binds (any omitted -> NULL).
PO_COLS = [
    "po_pk_id", "po_header_id", "po_line_id", "po_number", "business_unit", "currency_code",
    "document_status", "line_status", "po_creation_date", "approved_date", "revised_date", "buyer",
    "supplier", "supplier_site", "project_number", "requisition_number", "project_task_number",
    "project_task_name", "project_owning_org", "line_num", "po_line", "line_type", "item_number",
    "item_description", "line_description", "purchasing_category", "ordered_quantity", "quantity",
    "quantity_ordered", "uom", "unit_price", "ordered_amount", "order_amount", "total_amount",
    "line_total", "line_tax", "need_by_date", "promised_date", "requested_ship_date",
    "promised_ship_date", "destination_type_code", "match_option", "match_appr_level",
    "receive_close_tolerance", "receipt_days_exception_code", "days_early_receipt_allowed",
    "days_late_receipt_allowed", "quantity_received", "quantity_accepted", "quantity_rejected",
    "linloc_qty_billed", "quantity_cancelled", "consignment_quantity",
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
    po = sys.argv[1] if len(sys.argv) > 1 else "US165341"
    project = sys.argv[2] if len(sys.argv) > 2 else None
    task_name = os.environ.get("PR_TASK_NAME", "N/A")        # filter-only, must be non-null
    owning_org = os.environ.get("PR_OWNING_ORG", "N/A")      # filter-only, must be non-null

    q = urllib.parse.quote(f"OrderNumber={po}")
    data = fa_get(f"/purchaseOrders?q={q}&onlyData=true&expand=lines,lines.schedules&limit=1")
    items = data.get("items", [])
    if not items:
        print(f"No Fusion PO found for {po}")
        return
    h = items[0]
    posted = 0
    for l in kids(h.get("lines")):
        s = (kids(l.get("schedules")) or [{}])[0]
        net = l.get("Ordered") or 0
        tax = s.get("TotalTax") or 0
        row = {
            "po_pk_id": f"{h.get('POHeaderId')}{l.get('POLineId')}",
            "po_header_id": h.get("POHeaderId"), "po_line_id": l.get("POLineId"),
            "po_number": h.get("OrderNumber"), "business_unit": h.get("ProcurementBU"),
            "currency_code": h.get("CurrencyCode"), "document_status": h.get("Status"),
            "line_status": h.get("Status"), "po_creation_date": dp(h.get("CreationDate")),
            # purchaseOrders REST has no Submit/Approved/Revised date fields; OrderDate is the
            # order/approval date, LastUpdateDate the last-revision date. submit_date not exposed.
            "approved_date": dp(h.get("OrderDate")), "revised_date": dp(h.get("LastUpdateDate")),
            "buyer": h.get("Buyer"), "supplier": h.get("Supplier"), "supplier_site": h.get("SupplierSite"),
            "project_number": project, "requisition_number": h.get("Requisition"),
            "project_task_number": None, "project_task_name": task_name, "project_owning_org": owning_org,
            "line_num": l.get("LineNumber"), "po_line": l.get("LineNumber"), "line_type": l.get("LineType"),
            "item_number": l.get("Item"), "item_description": l.get("Description"),
            "line_description": l.get("Description"), "purchasing_category": l.get("Category"),
            "ordered_quantity": l.get("Quantity"), "quantity": l.get("Quantity"),
            "quantity_ordered": l.get("Quantity"), "uom": l.get("UOM"), "unit_price": l.get("Price"),
            "ordered_amount": l.get("Ordered"), "order_amount": l.get("Ordered"),
            "total_amount": net + tax, "line_total": net + tax, "line_tax": s.get("TotalTax"),
            "need_by_date": dp(s.get("RequestedDeliveryDate")), "promised_date": dp(s.get("PromisedDeliveryDate")),
            "requested_ship_date": dp(s.get("RequestedShipDate")), "promised_ship_date": dp(s.get("PromisedShipDate")),
            "destination_type_code": s.get("DestinationType"), "match_option": s.get("InvoiceMatchOption"),
            "match_appr_level": s.get("MatchApprovalLevelCode"),
            "receive_close_tolerance": s.get("ReceiptCloseTolerancePercent"),
            "receipt_days_exception_code": s.get("ReceiptDateExceptionActionCode"),
            "days_early_receipt_allowed": s.get("EarlyReceiptToleranceDays"),
            "days_late_receipt_allowed": s.get("LateReceiptToleranceDays"),
            "quantity_received": s.get("QuantityReceived"), "quantity_accepted": s.get("QuantityAccepted"),
            "quantity_rejected": s.get("QuantityRejected"), "linloc_qty_billed": s.get("QuantityBilled"),
            "quantity_cancelled": s.get("QuantityCancelled"), "consignment_quantity": None,
        }
        body = {k: row.get(k) for k in PO_COLS}   # full bind set; missing -> null
        ords_post("PDSCOraclePODetails", body)
        posted += 1
    print(f"PO {po}: posted {posted} line(s) via ORDS PDSCOraclePODetails (no DB connection)")


if __name__ == "__main__":
    main()
