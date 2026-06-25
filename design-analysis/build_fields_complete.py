# -*- coding: utf-8 -*-
"""Complete the Fields tab of the ProcureRite Requirements Metadata pack.
All other 20 tabs are already complete; only Fields was thin (40 rows, 5 pages empty).
Rebuilds Fields for all 12 pages from the live VBCS app inventory, keeps every other tab as-is."""
import re
import openpyxl

SRC = r"C:/Users/SaicharanVadlakonda/Downloads/PAAS-ProcureRite/PAAS-ProcureRite/Design Documentation/ProcureRite_Requirements_Metadata.xlsx"
OUT = r"C:/Users/SaicharanVadlakonda/Downloads/ProcureRite_Requirements_Metadata_COMPLETE.xlsx"

# per page: source_entity, read_only?, and fields [(label, source_attribute, field_type, lov_source)]
# lov_source in {ORDS, Fusion, Static, ''}
P = {}
P["PAGE-001"] = ("PDSCPlanDetails", False, [
    ("Project Number", "project_number", "LOV", "ORDS"), ("Project Name", "project_name", "text", ""),
    ("Business Unit", "business_unit", "LOV", "ORDS"), ("Project Organization", "organization_name", "LOV", "ORDS"),
    ("Supplier", "supplier", "LOV", "ORDS"), ("Supplier Email Address", "supplier_email_address", "LOV", "ORDS"),
    ("Enable Trace", "enableTrace", "boolean", "Static"),
    ("Action", "action", "text", ""), ("Task Number", "task_number", "LOV", "ORDS"),
    ("Task Name", "task_name", "text", ""), ("Critical", "critical_flag", "LOV", "Static"),
    ("Line Number", "line_number", "number", ""), ("Line Type", "line_type", "LOV", "ORDS"),
    ("Item Number", "item_number", "LOV", "ORDS"), ("Tag Number", "tag_number", "text", ""),
    ("Item Description", "item_desc", "text", ""), ("Item Category", "item_category", "LOV", "ORDS"),
    ("Planned Quantity", "planned_quantity", "number", ""), ("UOM", "uom", "LOV", "ORDS"),
    ("Planned Cost", "planned_cost", "currency", ""), ("Currency", "currency_code", "LOV", "Fusion"),
    ("Planned Start Date", "planned_start_date", "date", ""), ("Planned Finish Date", "planned_finish_date", "date", ""),
    ("Buyer", "buyer", "LOV", "Fusion"), ("Expenditure Type", "expenditure_type", "LOV", "ORDS"),
    ("Status", "status", "LOV", "Static"), ("Strategy Objective", "acquisition_strategy_objective", "LOV", "ORDS"),
    ("Inventory Organization", "inv_org_name", "LOV", "ORDS"), ("Destination Type", "destination_type", "LOV", "Static"),
    ("Requested Delivery Date", "requested_delivery_date", "date", ""), ("Enable Expediting", "enable_expediting", "boolean", "Static"),
])
P["PAGE-002"] = ("PDSCExecuteDetails", False, [
    ("Project Number", "project_number", "LOV", "ORDS"), ("Project Name", "project_name", "text", ""),
    ("Business Unit", "business_unit", "LOV", "ORDS"), ("Project Organization", "organization_name", "LOV", "ORDS"),
    ("Critical", "critical_flag", "LOV", "Static"), ("Actions", "action", "LOV", "Static"),
    ("Plan Line Number", "plan_line_number", "text", ""), ("Task Number", "task_number", "text", ""),
    ("Task Name", "task_name", "text", ""), ("Line Type", "line_type", "LOV", "ORDS"),
    ("Item", "item_number", "text", ""), ("Tag Number", "tag_number", "text", ""),
    ("Item Description", "item_desc", "text", ""), ("Category", "item_category", "LOV", "ORDS"),
    ("Planned Quantity", "planned_quantity", "number", ""), ("Order Quantity", "order_quantity", "number", ""),
    ("UOM", "uom", "LOV", "ORDS"), ("Lead Time", "lead_time", "number", ""),
    ("Acquisition Strategy Objective", "acquisition_strategy_objective", "LOV", "ORDS"), ("Status", "status", "LOV", "Static"),
    ("Negotiation", "negotiation", "text", ""), ("Purchase Requisition", "purchase_requisition", "text", ""),
    ("Purchase Order", "purchase_order", "text", ""), ("Total Ordered Quantity", "total_ordered_quantity", "number", ""),
    ("Remaining Quantity", "remaining_quantity", "number", ""), ("Buyer", "buyer", "LOV", "Fusion"),
    ("Inventory Organization", "inv_org_name", "LOV", "ORDS"), ("Destination Type", "destination_type", "LOV", "Static"),
    ("Requested Delivery Date", "requested_delivery_date", "date", ""), ("Expenditure Type", "expenditure_type", "LOV", "ORDS"),
    ("Supply Plan Initiated", "supply_plan_initiated", "text", ""),
    ("Negotiation Style", "negotiation_style", "LOV", "ORDS"), ("Negotiation Type", "negotiation_type", "LOV", "ORDS"),
    ("Negotiation Template", "negotiation_template", "LOV", "ORDS"), ("Supplier", "supplier", "LOV", "ORDS"),
    ("Supplier Site", "supplier_site", "LOV", "ORDS"), ("Currency", "currency_code", "LOV", "Fusion"),
])
P["PAGE-003"] = ("PDSCExpediteWorkbench", False, [
    ("Project Number", "project_number", "LOV", "ORDS"), ("Business Unit", "business_unit", "LOV", "ORDS"),
    ("Project Organization", "organization_name", "LOV", "ORDS"), ("Critical", "critical_flag", "LOV", "Static"),
    ("Assignee", "assignee", "LOV", "ORDS"),
    ("Purchasing Document Number", "purchasing_document_number", "text", ""), ("PO Number", "po_number", "text", ""),
    ("Line Status", "line_status", "LOV", "Static"), ("Item", "item", "text", ""),
    ("Item Description", "item_desc", "text", ""), ("Item Category", "item_category", "LOV", "ORDS"),
    ("UOM", "uom", "LOV", "ORDS"), ("Quantity", "quantity", "number", ""),
    ("Supplier", "supplier", "LOV", "ORDS"), ("Buyer", "buyer", "LOV", "Fusion"),
    ("Task Number", "task_number", "text", ""), ("Task Name", "task_name", "text", ""),
    ("Expenditure Type", "expenditure_type", "LOV", "ORDS"),
    ("Drawings Shared", "drawings_shared", "date", ""), ("Drawings Approved", "drawings_approved", "date", ""),
    ("Drawings Due Date", "drawings_due_date", "date", ""), ("Fabrication Scheduled Date", "fabrication_scheduled_date", "date", ""),
    ("Inspection at Vendor", "inspection_at_vendor", "date", ""), ("Inspection at Site", "inspection_at_site", "date", ""),
    ("Required On Site", "required_on_site", "date", ""), ("Required At Site Date", "required_at_site_date", "date", ""),
    ("Promised Delivery Date", "promised_delivery_date", "date", ""), ("Delivered to Site Date", "delivered_to_site_date", "date", ""),
    ("Hold Reason", "hold_reason", "text", ""),
    ("Communication Method", "communication_method", "LOV", "Static"), ("Email To", "to_address", "text", ""),
    ("Subject", "subject", "text", ""), ("Body", "body", "text", ""), ("Created By", "created_by", "text", ""),
    ("Attachment Type", "attachment_type", "LOV", "Static"), ("Document Title", "document_title", "text", ""),
    ("Activity / Action", "activity", "LOV", "Static"), ("Activity Assignee", "activity_assignee", "text", ""),
    ("Planned Date", "planned_date", "date", ""), ("Actual Date", "actual_date", "date", ""),
    ("Action Status", "action_status", "LOV", "Static"), ("Outcome / Remarks", "outcome_remarks", "text", ""),
])
P["PAGE-004"] = ("PDSCCostTracker", True, [
    ("Project Number", "project_number", "LOV", "ORDS"), ("Project Name", "project_name", "text", ""),
    ("Business Unit", "buname", "LOV", "ORDS"), ("Project Organization", "orgname", "LOV", "ORDS"),
    ("PO Number", "po_number", "LOV", "ORDS"), ("Supplier", "supplier", "LOV", "ORDS"),
    ("Task", "task_name", "LOV", "ORDS"), ("Item Number", "item_number", "LOV", "ORDS"),
    ("Item Category", "item_category", "LOV", "ORDS"),
    ("PO Line", "po_line", "number", ""), ("Item", "item_number2", "text", ""),
    ("Item Description", "item_description", "text", ""), ("Line Type", "line_type", "LOV", "ORDS"),
    ("Quantity Ordered", "quantity_ordered", "number", ""), ("Unit Price", "unit_price", "currency", ""),
    ("Order Amount", "order_amount", "currency", ""), ("Planned Cost", "planned_cost", "currency", ""),
    ("Planned Quantity", "planned_quantity", "number", ""), ("Quantity Received", "quantity_received", "number", ""),
    ("Amount Received", "amount_received", "currency", ""), ("Need By Date", "need_by_date", "date", ""),
    ("Promised Date", "promised_date", "date", ""), ("Buyer", "buyer", "text", ""),
    ("Currency Code", "currency_code", "text", ""), ("UOM", "uom", "text", ""),
])
P["PAGE-005"] = ("PDSCDeliveryTracker", True, [
    ("Project Number", "project_number", "LOV", "ORDS"), ("Project Name", "project_name", "text", ""),
    ("Business Unit", "business_unit", "LOV", "ORDS"), ("Project Organization", "organization_name", "LOV", "ORDS"),
    ("Purchasing Document Number", "purchasing_document_number", "text", ""), ("Item", "item_number", "text", ""),
    ("Item Description", "item_desc", "text", ""), ("Item Category", "item_category", "text", ""),
    ("Order Quantity", "order_quantity", "number", ""), ("Need By Date", "need_by_date", "date", ""),
    ("Promised Date", "promised_date", "date", ""), ("Delivered To Site Date", "delivered_to_site_date", "date", ""),
    ("Required At Site Date", "required_at_site_date", "date", ""), ("Buyer", "buyer", "text", ""),
    ("Supplier", "supplier", "text", ""), ("Task Number", "task_number", "text", ""),
    ("Task Name", "task_name", "text", ""), ("Expenditure Type", "expenditure_type", "text", ""),
    ("UOM", "uom", "text", ""), ("Status", "status", "text", ""),
    ("Drawings Shared", "drawings_shared", "date", ""), ("Drawings Approved", "drawings_approved", "date", ""),
    ("Drawings Due Date", "drawings_due_date", "date", ""), ("Fabrication Scheduled Date", "fabrication_scheduled_date", "date", ""),
    ("Inspection at Vendor", "inspection_at_vendor", "date", ""), ("Inspection at Site", "inspection_at_site", "date", ""),
    ("Received Date", "received_date", "date", ""), ("Quantity Received", "quantity_received", "number", ""),
])
P["PAGE-006"] = ("PDSCMaterialAlloc", False, [
    ("Project Number", "projectnumber", "LOV", "ORDS"), ("Business Unit", "businnesUnit", "LOV", "ORDS"),
    ("PO Number", "ponumber", "LOV", "ORDS"), ("Item Number", "itemNumber", "LOV", "ORDS"),
    ("Project Name", "projectname", "text", ""),
    ("Receipt ID", "pdsc_receipt_id", "number", ""), ("Item Number (rcpt)", "item_number", "text", ""),
    ("Quantity", "quantity", "number", ""), ("Quantity Received", "received_quantity", "number", ""),
    ("Receipt Status", "status", "text", ""), ("Destination Organization", "destinationId", "number", ""),
    ("Requisition Line ID", "oracle_requisition_line_id", "number", ""), ("PO Header ID", "po_header_id", "number", ""),
    ("PO Line ID", "po_line_id", "number", ""), ("Subinventory", "subinventory", "text", ""),
    ("Oracle Receipt Number", "oracle_receipt_number", "text", ""),
])
P["PAGE-007"] = ("PDSCPlanDetailsAuditLog", True, [
    ("Project Number", "project_number", "LOV", "ORDS"), ("Plan Line Number", "line_number", "LOV", "ORDS"),
    ("Audit ID", "audit_id", "number", ""), ("Plan ID", "plan_id", "number", ""),
    ("Item Number", "item_number", "text", ""), ("Item Description", "item_desc", "text", ""),
    ("Item Category", "item_category", "text", ""), ("Planned Quantity", "planned_quantity", "number", ""),
    ("UOM", "uom", "text", ""), ("Task Number", "task_number", "text", ""), ("Task Name", "task_name", "text", ""),
    ("Buyer", "buyer", "text", ""), ("Status", "status", "text", ""), ("Planned Cost", "planned_cost", "currency", ""),
    ("Currency Code", "currency_code", "text", ""), ("Planned Start Date", "planned_start_date", "date", ""),
    ("Planned Finish Date", "planned_finish_date", "date", ""), ("Requested Delivery Date", "requested_delivery_date", "date", ""),
    ("Modified Value", "modified_value", "text", ""), ("Updated By", "updated_by", "text", ""),
    ("Acquisition Strategy Objective", "acquisition_strategy_objective", "text", ""), ("Expenditure Type", "expenditure_type", "text", ""),
    ("Line Type", "line_type", "text", ""), ("Destination Type", "destination_type", "text", ""),
    ("Inventory Organization", "inv_org_name", "text", ""),
])
P["PAGE-008"] = ("SupplyExceptions", True, [
    ("ID", "id", "number", ""), ("Item", "item", "text", ""), ("Order Quantity", "orderQuantity", "number", ""),
    ("Need By Date", "needByDate", "date", ""), ("Material Available Date", "materialAvailableDate", "date", ""),
    ("Warehouse", "warehouse", "text", ""), ("Project", "project", "text", ""), ("Task", "task1", "text", ""),
])
P["PAGE-009"] = ("PDSCPRViewOnlyForm", True, [
    ("Project Number", "project_number", "LOV", "ORDS"), ("Req Number", "requisition_number", "LOV", "ORDS"),
    ("Line Number", "line_number", "number", ""), ("Line Type", "line_type", "LOV", "ORDS"),
    ("Item", "item_number", "text", ""), ("Item Description", "item_description", "text", ""),
    ("Item Revision", "item_revision", "text", ""), ("Category Name", "category_name", "text", ""),
    ("UNSPSC Code", "unspsc_code", "text", ""), ("Quantity", "quantity", "number", ""),
    ("UOM Code", "uom_code", "text", ""), ("Unit Price", "unit_price", "currency", ""),
    ("Distribution Amount", "distribution_amount", "currency", ""), ("Line Status", "line_status", "text", ""),
    ("Conversion Rate Type", "rate_type", "text", ""), ("Conversion Rate Date", "rate_date", "date", ""),
    ("Conversion Rate", "rate", "number", ""), ("Sales Order Number", "sales_order_number", "text", ""),
    ("Requestor", "created_by", "text", ""), ("Need By Date", "need_by_date", "date", ""),
])
P["PAGE-010"] = ("PDSCPOViewOnlyForm", True, [
    ("Project Number", "project_number", "LOV", "ORDS"), ("PO Number", "po_number", "LOV", "ORDS"),
    ("PO Line", "po_line", "number", ""), ("Item", "item_number", "text", ""),
    ("Item Description", "item_description", "text", ""), ("Line Type", "line_type", "text", ""),
    ("Quantity Ordered", "quantity_ordered", "number", ""), ("Quantity Received", "quantity_received", "number", ""),
    ("Quantity Accepted", "quantity_accepted", "number", ""), ("Quantity Rejected", "quantity_rejected", "number", ""),
    ("Unit Price", "unit_price", "currency", ""), ("Line Total", "line_total", "currency", ""),
    ("Need By Date", "need_by_date", "date", ""), ("Promised Date", "promised_date", "date", ""),
    ("Line Status", "line_status", "text", ""), ("Supplier", "supplier_name", "text", ""), ("UOM", "uom_code", "text", ""),
])
P["PAGE-011"] = ("PDSCAppMaintenance", False, [
    ("Business Unit", "buName", "LOV", "ORDS"), ("Project Template", "projectTemplate", "LOV", "Fusion"),
    ("Group Type", "groupType", "text", ""), ("Approval Type", "approvalType", "LOV", "Static"),
    ("Approval Value", "approvalValue", "text", ""), ("Buyer Name", "buyerName", "text", ""),
    ("User Name", "userName", "text", ""), ("Email", "email", "text", ""), ("Active Flag", "activeFlag", "LOV", "Static"),
    ("Content Server", "content_server", "text", ""), ("Server URL", "server_url", "text", ""),
    ("Instance URL", "instance_url", "text", ""), ("Externally Managed", "externally_managed", "boolean", "Static"),
    ("Negotiated By Preparer", "negotiated_by_preparer", "boolean", "Static"), ("Buyer Managed Transport", "buyer_managed_transport", "boolean", "Static"),
    ("Receipt Required", "receipt_required", "boolean", "Static"), ("Inspection Required", "inspection_required", "boolean", "Static"),
    ("Pay On Receipt", "pay_on_receipt", "boolean", "Static"), ("Receipt Routing", "receipt_routing", "LOV", "Static"),
    ("Invoice Match Option", "invoice_match_option_code", "LOV", "Static"), ("Required Acknowledgment", "required_acknowledgment", "LOV", "Static"),
    ("Supplier Communication Method", "supplier_communication_method", "LOV", "Static"), ("Negotiation Type", "negotiation_type", "LOV", "Static"),
])
P["PAGE-012"] = ("itemsV2 / PDSCCreateItem", False, [
    ("Business Unit", "businnesUnit", "LOV", "ORDS"), ("Organization", "organizationcode", "LOV", "ORDS"),
    ("Inventory Organization", "inv_org_name", "LOV", "ORDS"), ("Item Number", "itemNumber", "text", ""),
    ("Item Description", "descrption", "text", ""), ("UOM", "uom", "LOV", "ORDS"),
    ("Lifecycle Phase", "lifecyclephase", "LOV", "Static"), ("Template", "template", "LOV", "Fusion"),
    ("Status", "status", "LOV", "Static"),
])

REQUIRED = {"Project Number", "Item Number", "Item", "Task Number", "Line Type", "Expenditure Type",
            "Planned Quantity", "Quantity Received", "Req Number", "PO Number", "Business Unit",
            "UOM", "Order Quantity", "Email To", "Communication Method", "Activity / Action"}
CONF_KW = ("cost", "price", "amount", "total", "margin", "email")


def camel(label):
    parts = re.sub(r"[^A-Za-z0-9 ]", "", label).split()
    if not parts:
        return "field"
    return parts[0].lower() + "".join(w.capitalize() for w in parts[1:])


wb = openpyxl.load_workbook(SRC)
ws = wb["Fields"]
# find header row (first cell == field_id)
hrow = None
for r in range(1, ws.max_row + 1):
    if str(ws.cell(r, 1).value).strip() == "field_id":
        hrow = r
        break
hdr = {str(ws.cell(hrow, c).value).strip(): c for c in range(1, ws.max_column + 1) if ws.cell(hrow, c).value}
# clear old data rows
if ws.max_row > hrow:
    ws.delete_rows(hrow + 1, ws.max_row - hrow)


def put(r, col, val):
    if col in hdr:
        ws.cell(r, hdr[col], val)


n = 0
row = hrow + 1
for pid, (entity, readonly, fields) in P.items():
    seen = set()
    for (label, attr, ftype, lov) in fields:
        fname = camel(label)
        if fname in seen:
            fname += "2"
        seen.add(fname)
        n += 1
        fid = "FLD-%03d" % n
        conf = any(k in label.lower() for k in CONF_KW)
        is_email = "email" in label.lower()
        put(row, "field_id", fid); put(row, "page_id", pid); put(row, "field_name", fname)
        put(row, "label", label); put(row, "source_entity", entity); put(row, "source_attribute", attr)
        put(row, "field_type", ftype)
        put(row, "required_flag", "Yes" if label in REQUIRED else "No")
        put(row, "editable_flag", "No" if (readonly or label in ("Project Name", "Status", "Audit ID", "Plan ID")) else "Yes")
        put(row, "visible_flag", "Yes")
        put(row, "derived_flag", "No")
        put(row, "lov_source_type", lov)
        put(row, "lov_source_ref", ("ORDS PDSC" if lov == "ORDS" else ("Fusion fscmRestApi" if lov == "Fusion" else ("static list" if lov == "Static" else ""))))
        put(row, "sensitivity_class", "confidential" if conf else "internal")
        put(row, "pii_flag", "Yes" if is_email else "No")
        put(row, "audit_capture_flag", "Yes")
        put(row, "searchable_flag", "Yes"); put(row, "sortable_flag", "Yes")
        put(row, "filterable_flag", "Yes"); put(row, "exportable_flag", "Yes")
        put(row, "notes", "Read-only view" if readonly else "")
        row += 1

wb.save(OUT)
print("SAVED:", OUT)
print("total fields written:", n)
from collections import Counter
print("per page:", dict(Counter(pid for pid in P for _ in P[pid][2])))
