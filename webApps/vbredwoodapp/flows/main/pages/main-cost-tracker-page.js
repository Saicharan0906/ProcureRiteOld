/* Copyright (c) 2026, Oracle and/or its affiliates */
define([
  'ojs/ojrowdatagridprovider',
  'ojs/ojarraydataprovider'
], function (RowDataGridProvider, ArrayDataProvider) {
  'use strict';

  var PageModule = function PageModule() {};

  // ── Read-only data-grid (parity with the Plan / Execution pages — never ship an oj-table on a
  //    "done" page). Column ORDER = DG_FIELDS = cellTemplate columnIndex order. Special cells:
  //    3 item_description (semibold), 8 po_creation_date (date), 9 document_status (pill),
  //    12 line_status (pill). Keep DG_FIELDS / DG_HEADERS / the cellTemplate index conditions in
  //    lock-step if the order changes (PR-032). The width map is order-INDEPENDENT (computed from
  //    the header label length) so reordering can't leave a stale per-index width. ──
  var DG_FIELDS = [
    'plan_task_number', 'plan_task_name', 'item_number', 'item_description', 'purchasing_category',
    'supplier', 'plan_buyer', 'po_number', 'po_creation_date', 'document_status', 'supplier_site',
    'line_type', 'line_status', 'unit_price', 'ordered_amount', 'line_tax', 'line_total',
    'match_option', 'match_appr_level', 'planned_cost', 'planned_quantity', 'ordered_quantity',
    'uom', 'quantity_received', 'quantity_accepted', 'quantity_rejected', 'linloc_qty_billed',
    'quantity_cancelled', 'consignment_quantity'
  ];
  var DG_HEADERS = [
    'Task Number', 'Task Name', 'Item Number', 'Item Description', 'Item Category',
    'Supplier', 'Buyer', 'PO Number', 'PO Creation Date', 'Status', 'Supplier Site',
    'Line Type', 'Line Status', 'Unit Price', 'Ordered Amount', 'Tax', 'Total',
    'Match Option', 'Match Approval Level', 'Planned Cost', 'Planned Quantity', 'Ordered Quantity',
    'UOM', 'Quantity Received', 'Quantity Accepted', 'Quantity Rejected', 'Quantity Billed',
    'Quantity Cancelled', 'Consignment Quantity'
  ];
  var NUMERIC = {
    unit_price: 1, ordered_amount: 1, line_tax: 1, line_total: 1, planned_cost: 1,
    planned_quantity: 1, ordered_quantity: 1, quantity_received: 1, quantity_accepted: 1,
    quantity_rejected: 1, linloc_qty_billed: 1, quantity_cancelled: 1, consignment_quantity: 1
  };

  // Build the RowDataGridProvider over the cost-tracker rows (verified equiprite/Plan pattern:
  // new RowDataGridProvider.RowDataGridProvider(new ArrayDataProvider(...))). Cost lines have no
  // single unique id, so key by row @index (read-only grid — rebuilt on every reload/sort).
  PageModule.prototype.initCostGridData = function (rows) {
    var data = Array.isArray(rows) ? rows : [];
    // Real scalar row key (NOT '@index' — index keys are unstable under loadMoreOnScroll and the
    // grid body renders empty even with rows; the Execution grid keys on a real field). PR-082.
    data.forEach(function (r, i) { if (r) r.__rk = i; });
    var adp = new ArrayDataProvider(data, { keyAttributes: '__rk' });
    return new RowDataGridProvider.RowDataGridProvider(adp, {
      columns: { databody: DG_FIELDS },
      columnHeaders: { column: DG_HEADERS.map(function (h) { return { data: h }; }) }
    });
  };

  // Header label for the columnHeaderTemplate (context has no .index; label at item.data.data).
  PageModule.prototype.hdrText = function (header) {
    try { return header.item.data.data; } catch (e) { return ''; }
  };

  // Per-column width so headers/cells aren't clipped (oj-data-grid defaults are too narrow).
  // Computed from the header label length (same formula as app fitColumns) -> order-independent.
  PageModule.prototype.columnHeaderStyle = function (headerContext) {
    var label = DG_HEADERS[headerContext.index] || '';
    var w = Math.max(130, Math.ceil(label.length * 9) + 56);
    return 'width:' + w + 'px';
  };

  // ── Client-side column sort (clickable header rebuilds the provider sorted) ──
  PageModule.prototype.fieldForHeader = function (header) {
    var i = DG_HEADERS.indexOf(this.hdrText(header));
    return i >= 0 ? DG_FIELDS[i] : '';
  };
  PageModule.prototype.sortCostByHeader = function (header, $page) {
    var i = DG_HEADERS.indexOf(this.hdrText(header));
    if (i >= 0) this.sortCost(i, $page);
  };
  PageModule.prototype.sortCost = function (index, $page) {
    var field = DG_FIELDS[index];
    if (!field || !$page) return;
    var dir = ($page.variables.costSortField === field && $page.variables.costSortDir === 'asc') ? 'desc' : 'asc';
    var numeric = !!NUMERIC[field];
    var rows = ($page.variables.costLinesArray || []).slice();
    rows.sort(function (a, b) {
      var av = a ? a[field] : null, bv = b ? b[field] : null;
      if (numeric) { av = Number(av) || 0; bv = Number(bv) || 0; return dir === 'asc' ? av - bv : bv - av; }
      av = (av == null ? '' : String(av)).toLowerCase();
      bv = (bv == null ? '' : String(bv)).toLowerCase();
      if (av < bv) return dir === 'asc' ? -1 : 1;
      if (av > bv) return dir === 'asc' ? 1 : -1;
      return 0;
    });
    $page.variables.costSortField = field;
    $page.variables.costSortDir = dir;
    $page.variables.costLinesArray = rows;
    $page.variables.costGridData = this.initCostGridData(rows);
  };

  // Sum a numeric field across all rows (KPI band: Planned Cost / Ordered Amount).
  PageModule.prototype.kpiSum = function (arr, field) {
    if (!arr || !arr.length) return 0;
    var total = 0;
    for (var i = 0; i < arr.length; i++) {
      var v = arr[i] ? Number(arr[i][field]) : 0;
      if (!isNaN(v)) total += v;
    }
    return Math.round(total * 100) / 100;
  };

  // Count distinct non-empty values of a field (KPI band: PO Count).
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
  // Reused for both document_status and line_status:
  //   green = approved/open/received/complete/closed; amber = in process/incomplete/pending;
  //   red = cancelled/rejected/error; grey = default.
  PageModule.prototype.statusClass = function (v) {
    var s = String(v || '').toLowerCase();
    var c = 'pr-pill-grey';
    if (/cancel|reject|error|fail/.test(s)) c = 'pr-pill-red';
    else if (/approv|open|receiv|complete|closed|finally closed|done|success/.test(s)) c = 'pr-pill-green';
    else if (/in process|incomplete|pending|partial|progress|submit|hold/.test(s)) c = 'pr-pill-amber';
    return 'pr-pill ' + c;
  };

  // Format an ISO/date string to "MON D, YYYY"; '' for null.
  PageModule.prototype.formatDate = function (dateStr) {
    if (!dateStr) return '';
    var d = new Date(dateStr);
    if (isNaN(d.getTime())) return dateStr;
    var months = ['JAN', 'FEB', 'MAR', 'APR', 'MAY', 'JUN', 'JUL', 'AUG', 'SEP', 'OCT', 'NOV', 'DEC'];
    return months[d.getMonth()] + ' ' + d.getDate() + ', ' + d.getFullYear();
  };

  // Export the cost-tracker lines to CSV (client-side Blob download; mirrors the Plan/Expedite Export).
  // Uses the grid's visible columns (DG_FIELDS/DG_HEADERS) so the file matches the on-screen grid.
  PageModule.prototype.exportCostCsv = function (rows) {
    rows = rows || [];
    var esc = function (v) { v = (v == null ? '' : String(v)); return '"' + v.replace(/"/g, '""') + '"'; };
    var out = [DG_HEADERS.map(esc).join(',')];
    rows.forEach(function (r) { out.push(DG_FIELDS.map(function (f) { return esc(r ? r[f] : ''); }).join(',')); });
    var csv = '﻿' + out.join('\r\n');
    var blob = new Blob([csv], { type: 'text/csv;charset=utf-8;' });
    var url = URL.createObjectURL(blob);
    var a = document.createElement('a');
    a.href = url; a.download = 'cost-tracker.csv'; a.style.display = 'none';
    document.body.appendChild(a); a.click(); document.body.removeChild(a);
    setTimeout(function () { URL.revokeObjectURL(url); }, 1500);
  };

  return PageModule;
});
