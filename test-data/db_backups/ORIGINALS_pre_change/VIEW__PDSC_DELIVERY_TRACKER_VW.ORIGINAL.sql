-- ORIGINAL PDSC_DELIVERY_TRACKER_VW (unchanged in DB; handler no longer uses it). 2026-06-25.
CREATE OR REPLACE VIEW PDSC_DELIVERY_TRACKER_VW AS
(select distinct delivery."PLAN_PROJECT_NUMBER",delivery."PLAN_TASK_NUMBER",delivery."PLAN_TASK_NAME",
  delivery."PLAN_UOM",delivery."PLAN_BUYER",delivery."PO_PK_ID",delivery."PO_HEADER_ID",
  delivery."PO_LINE_ID",delivery."PO_DISTRIBUTION_ID",delivery."REQ_DISTRIBUTION_ID",
  delivery."PO_NUMBER",delivery."PRC_BU_ID",delivery."BUSINESS_UNIT",delivery."LAST_UPDATE_DATE",
  delivery."LAST_UPDATED_BY",delivery."SUMMARY_FLAG",delivery."CREATED_BY",delivery."PJC_PROJECT_ID",
  delivery."FOB_LOOKUP_CODE",delivery."FREIGHT_TERMS_LOOKUP_CODE",delivery."CURRENCY_CODE",delivery."REVISED_DATE",
  delivery."APPROVED_FLAG",delivery."APPROVED_DATE",delivery."COMMENTS",delivery."CLOSED_DATE",delivery."PAY_ON_CODE",
  delivery."SUBMIT_DATE",delivery."EMAIL_ADDRESS",delivery."LINE_STATUS",delivery."LINE_NUM",delivery."ITEM_NUMBER",
  delivery."ITEM_DESCRIPTION",delivery."EXPIRATION_DATE",delivery."PROJECT_NAME",delivery."PROJECT_NUMBER",
  delivery."PJC_TASK_ID",delivery."PROJECT_TASK_NUMBER",delivery."PROJECT_TASK_NAME",delivery."PROJECT_OWNING_ORG",
  delivery."PO_CREATION_DATE",delivery."AGENT_ID",delivery."BUYER",delivery."VENDOR_ID",delivery."SUPPLIER",
  delivery."VENDOR_SITE_ID",delivery."SUPPLIER_SITE",delivery."PO_LINE",delivery."LINE_TYPE_ID",delivery."LINE_TYPE",
  delivery."LINE_DESCRIPTION",delivery."CATEGORY_ID",delivery."PURCHASING_CATEGORY",delivery."ORDERED_QUANTITY",
  delivery."UOM_CODE",delivery."UOM",delivery."UNIT_PRICE",delivery."ORDERED_AMOUNT",delivery."CURR_CONV_RATE",
  delivery."SHIP_TO_LOCATION_ID",delivery."SHIP_TO_LOCATION",delivery."QUANTITY_ORDERED",delivery."QUANTITY_DELIVERED",
  delivery."QUANTITY_BILLED",delivery."QUANTITY_CANCELLED",delivery."CONSIGNMENT_QUANTITY",delivery."REQ_HEADER_REFERENCE_NUM",
  delivery."REQ_LINE_REFERENCE_NUM",delivery."RATE_DATE",delivery."AMOUNT_BILLED",delivery."DESTINATION_TYPE_CODE",delivery."DISTRIBUTION_NUM"
  ,delivery."REQUISITION_NUMBER",delivery."REQ_LINE_NUMBER",delivery."LINE_LOCATION_ID",delivery."SCHEDULE_STATUS",delivery."TRX_BUSINESS_CATEGORY",delivery."AUTO_CLOSURE_MODE",delivery."REQ_BU_ID",delivery."LIN_REQ_BUSINESS_UNIT",delivery."ASSESSABLE_VALUE",delivery."QUANTITY",delivery."QUANTITY_RECEIVED",delivery."QUANTITY_ACCEPTED",delivery."QUANTITY_REJECTED",delivery."LINLOC_QTY_BILLED",delivery."LINLOC_QUANTITY_CANCELLED",delivery."NEED_BY_DATE",delivery."PROMISED_DATE",delivery."LAST_ACCEPT_DATE",delivery."PRICE_OVERRIDE",delivery."QTY_RCV_TOLERANCE",delivery."QTY_RCV_EXCEPTION_CODE",delivery."ENFORCE_SHIP_TO_LOCATION_CODE",delivery."ALLOW_SUBSTITUTE_RECEIPTS_FLAG",delivery."DAYS_EARLY_RECEIPT_ALLOWED",delivery."DAYS_LATE_RECEIPT_ALLOWED",delivery."RECEIPT_DAYS_EXCEPTION_CODE",delivery."INVOICE_CLOSE_TOLERANCE",delivery."RECEIVE_CLOSE_TOLERANCE",delivery."SHIP_TO_ORGANIZATION_ID",delivery."SHIPMENT_NUM",delivery."SHIPMENT_TYPE",delivery."RECEIVING_ROUTING_ID",delivery."ACCRUE_ON_RECEIPT_FLAG",delivery."CLOSED_REASON",delivery."LINLOC_CLOSED_DATE",delivery."CLOSED_BY",delivery."SOLDTO_BU_ID",delivery."QUANTITY_SHIPPED",delivery."MATCH_OPTION",delivery."SECONDARY_QUANTITY_RECEIVED",delivery."AMOUNT_RECEIVED",delivery."LIN_LOC_AMOUNT_BILLED",delivery."SHIPMENT_CLOSED_DATE",delivery."CLOSED_FOR_RECEIVING_DATE",delivery."CLOSED_FOR_INVOICE_DATE",delivery."VALUE_BASIS",delivery."MATCHING_BASIS",delivery."SHIPPING_UOM_CODE",delivery."SHIPPING_UOM_QUANTITY_RECEIVED",delivery."SHIPPING_UOM_QUANTITY_ACCEPTED",delivery."SHIPPING_UOM_QUANTITY_REJECTED",delivery."SHIPPING_UOM_QUANTITY_SHIPPED",delivery."SHIPPING_UOM_QUANTITY_CANCELED",delivery."SHIPPING_UOM_QUANTITY",delivery."PRODUCT_TYPE",delivery."DOCUMENT_STATUS",delivery."BILL_TO_LOCATION",delivery."BILLTO_BU",delivery."SOLDTO_LE",delivery."REQ_BU",delivery."LINE_TAX",delivery."LINE_TOTAL",delivery."REQUESTED_SHIP_DATE",delivery."PROMISED_SHIP_DATE",delivery."CHARGE_ACCOUNT",delivery."MATCH_APPR_LEVEL",delivery."RECEIPT_ROUTING",delivery."ORDER_AMOUNT",
  delivery."TOTAL_AMOUNT",po_act.action_details, 
  po_act.planned_date, po_act.assignee, po_act.status action_status, po_act.actual_date,po_act.outcome_remarks
  from ( select  plan.project_number plan_project_number,plan.task_number 
  plan_task_number, plan.task_name plan_task_name, plan.uom plan_uom, plan.buyer plan_buyer ,
oracle_po.*                                                                                                                  
from RITE_PDSC_ORACLE_PO_DETAILS oracle_po, RITE_PDSC_PLAN_DETAILS plan,
RITE_PDSC_EXECUTE_DETAILS execute, RITE_PDSC_PO_DETAILS atp_po
where plan.plan_id = execute.plan_id
and execute.execute_id = atp_po.execute_id
and atp_po.po_number =  oracle_po.po_number
 )delivery,rite_pdsc_po_additional_actions po_act
where po_act.po_header_id(+)= delivery.po_header_id )
