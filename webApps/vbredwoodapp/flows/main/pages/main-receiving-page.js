/* Copyright (c) 2026, Oracle and/or its affiliates */
define([], function () {
  'use strict';

  var PageModule = function PageModule() {};

  // Sum a numeric field across all rows (KPI band: Total Ordered / Total Received).
  PageModule.prototype.kpiSum = function (arr, field) {
    if (!arr || !arr.length) return 0;
    var total = 0;
    for (var i = 0; i < arr.length; i++) {
      var v = arr[i] ? Number(arr[i][field]) : 0;
      if (!isNaN(v)) total += v;
    }
    return Math.round(total * 100) / 100;
  };

  // Count distinct non-empty values of a field (KPI band: Distinct POs).
  PageModule.prototype.distinctCount = function (arr, field) {
    if (!arr || !arr.length) return 0;
    var seen = Object.create(null);
    var n = 0;
    for (var i = 0; i < arr.length; i++) {
      var v = arr[i] ? arr[i][field] : null;
      if (v != null && v !== '' && !seen[v]) { seen[v] = 1; n++; }
    }
    return n;
  };

  // ── Class-based semantic pill (bound via :class — :style strings don't apply here) ──
  // line_status: green = received/closed/complete; amber = open/partial/in process;
  //   red = cancelled/rejected; grey = default.
  PageModule.prototype.statusClass = function (v) {
    var s = String(v || '').toLowerCase();
    var c = 'pr-pill-grey';
    if (/cancel|reject/.test(s)) c = 'pr-pill-red';
    else if (/receiv|closed|complete/.test(s)) c = 'pr-pill-green';
    else if (/open|partial|in process/.test(s)) c = 'pr-pill-amber';
    return 'pr-pill ' + c;
  };

  // ── Create Receipt payload builders (ported verbatim from the original app) ──

  // Fusion receivingReceiptRequests body. `response` is the getPDSCAppMaintenance row
  // (receipt source / transaction-type constants); `linedata` is [selected grid row];
  // `curr` carries the entered received_quantity.
  PageModule.prototype.getreceiptdata = function (ponumber, curr, linedata, response) {
    return {
      "ReceiptSourceCode": response.receipt_source_code,
      "OrganizationCode": linedata[0].organization_code,
      "VendorName": linedata[0].supplier,
      "VendorSiteCode": linedata[0].supplier_site,
      "lines": [
        {
          "ReceiptSourceCode": response.receipt_source_code,
          "SourceDocumentCode": response.source_document_code,
          "TransactionType": response.transaction_type,
          "AutoTransactCode": response.auto_transact_code,
          "OrganizationCode": linedata[0].organization_code,
          "DocumentNumber": ponumber,
          // Receive against the SELECTED PO line, not always line 1 — multi-line POs share a
          // po_number, so a hardcoded 1 received every line against line 1 (PR-099). line_num is
          // resolved live by POLineId in openCreateReceiptChain.
          "DocumentLineNumber": (linedata[0].line_num != null ? Number(linedata[0].line_num) : 1),
          "POHeaderId": linedata[0].po_header_id,
          "Quantity": curr.received_quantity,
          "UnitOfMeasure": linedata[0].plan_uom
        }
      ]
    };
  };

  // ORDS draft-receipt stage body (postPDSCGetReceiptDetailsForExec, before Fusion post).
  PageModule.prototype.savereceiptdata = function (curr) {
    return {
      "pdsc_receipt_id": null,
      "execute_id": curr.execute_id,
      "plan_id": null,
      "receipt_number": null,
      "item_number": curr.item_number,
      "received_date": null,
      "req_clob": null,
      "status": null,
      "po_id": curr.po_header_id,
      "order_quantity": curr.ordered_quantity,
      "received_quantity": curr.quantity_received,
      "returned_quantity": null,
      "rejected_quantity": null
    };
  };

  // ORDS final-persist body (postPDSCGetReceiptDetailsForExec, after Fusion post).
  PageModule.prototype.savereceiptdata1 = function (curr) {
    return {
      "pdsc_receipt_id": curr.pdsc_receipt_id,
      "execute_id": curr.execute_id,
      "plan_id": null,
      "receipt_number": curr.receipt_number,
      "oracle_receipt_id": curr.oracle_receipt_id,
      "item_number": curr.item_number,
      "received_date": null,
      "req_clob": null,
      "status": curr.status,
      "po_id": curr.po_id,
      "error_message": curr.error_message,
      "order_quantity": curr.order_quantity,
      "received_quantity": curr.received_quantity,
      "returned_quantity": null,
      "rejected_quantity": null
    };
  };

  return PageModule;
});
