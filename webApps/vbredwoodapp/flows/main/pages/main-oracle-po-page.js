/* Copyright (c) 2026, Oracle and/or its affiliates */
define([
  'ojs/ojrowdatagridprovider',
  'ojs/ojarraydataprovider'
], function (RowDataGridProvider, ArrayDataProvider) {
  'use strict';

  var PageModule = function PageModule() {};

  // ── Read-only data-grid (parity with the Plan / Execution / Cost Tracker pages — never ship an
  //    oj-table on a "done" page). Column ORDER = DG_FIELDS = cellTemplate columnIndex order. Special
  //    cells: 1 line_type (pill), 2 line_status (pill), 4 item_description (semibold),
  //    11 need_by_date / 12 promised_date / 13 requested_ship_date / 14 promised_ship_date (dates).
  //    Keep DG_FIELDS / DG_HEADERS / the cellTemplate index conditions in lock-step if the order
  //    changes. The width map is order-INDEPENDENT (computed from the header label length). ──
  var DG_FIELDS = [
    'line_num', 'line_type', 'line_status', 'item_number', 'item_description',
    'ordered_quantity', 'uom', 'unit_price', 'ordered_amount', 'line_tax', 'line_total',
    'need_by_date', 'promised_date', 'requested_ship_date', 'promised_ship_date',
    'purchasing_category', 'atp_requisition_number', 'destination_type_code', 'match_option',
    'match_appr_level', 'receive_close_tolerance', 'receipt_days_exception_code',
    'days_early_receipt_allowed', 'days_late_receipt_allowed', 'quantity_received',
    'quantity_accepted', 'quantity_rejected', 'linloc_qty_billed', 'quantity_cancelled',
    'consignment_quantity'
  ];
  var DG_HEADERS = [
    'Line Number', 'Line Type', 'Line Status', 'Item', 'Item Description',
    'Quantity', 'UOM', 'Unit Price', 'Ordered Amount', 'Tax', 'Total',
    'Requested Delivery Date', 'Promised Delivery Date', 'Requested Ship Date', 'Promised Ship Date',
    'Category', 'Requisition Number', 'Destination Type', 'Invoice Match Option',
    'Match Approval Level', 'Receipt Close Tolerance Percent', 'Receipt Date Exception',
    'Early Receipt Tolerance Days', 'Late Receipt Tolerance Days', 'Quantity Received',
    'Quantity Accepted', 'Quantity Rejected', 'Quantity Billed', 'Quantity Cancelled',
    'Consignment Quantity'
  ];
  var NUMERIC = {
    ordered_quantity: 1, unit_price: 1, ordered_amount: 1, line_tax: 1, line_total: 1,
    receive_close_tolerance: 1, days_early_receipt_allowed: 1, days_late_receipt_allowed: 1,
    quantity_received: 1, quantity_accepted: 1, quantity_rejected: 1, linloc_qty_billed: 1,
    quantity_cancelled: 1, consignment_quantity: 1
  };

  // Build the RowDataGridProvider over the PO lines (verified equiprite/Plan pattern:
  // new RowDataGridProvider.RowDataGridProvider(new ArrayDataProvider(...))). PO lines have no
  // single unique id, so key by row @index (read-only grid — rebuilt on every reload/sort).
  PageModule.prototype.initPoGridData = function (rows) {
    var data = Array.isArray(rows) ? rows : [];
    // Real scalar row key (NOT '@index' — unstable under loadMoreOnScroll -> empty grid body). PR-082.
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
  PageModule.prototype.sortPoByHeader = function (header, $page) {
    var i = DG_HEADERS.indexOf(this.hdrText(header));
    if (i >= 0) this.sortPo(i, $page);
  };
  PageModule.prototype.sortPo = function (index, $page) {
    var field = DG_FIELDS[index];
    if (!field || !$page) return;
    var dir = ($page.variables.poSortField === field && $page.variables.poSortDir === 'asc') ? 'desc' : 'asc';
    var numeric = !!NUMERIC[field];
    var rows = ($page.variables.poLinesArray || []).slice();
    rows.sort(function (a, b) {
      var av = a ? a[field] : null, bv = b ? b[field] : null;
      if (numeric) { av = Number(av) || 0; bv = Number(bv) || 0; return dir === 'asc' ? av - bv : bv - av; }
      av = (av == null ? '' : String(av)).toLowerCase();
      bv = (bv == null ? '' : String(bv)).toLowerCase();
      if (av < bv) return dir === 'asc' ? -1 : 1;
      if (av > bv) return dir === 'asc' ? 1 : -1;
      return 0;
    });
    $page.variables.poSortField = field;
    $page.variables.poSortDir = dir;
    $page.variables.poLinesArray = rows;
    $page.variables.poGridData = this.initPoGridData(rows);
  };

  // Format an ISO/date string to "MON D, YYYY"; '' for null.
  PageModule.prototype.formatDate = function (dateStr) {
    if (!dateStr) return '';
    var d = new Date(dateStr);
    if (isNaN(d.getTime())) return dateStr;
    var months = ['JAN', 'FEB', 'MAR', 'APR', 'MAY', 'JUN', 'JUL', 'AUG', 'SEP', 'OCT', 'NOV', 'DEC'];
    return months[d.getMonth()] + ' ' + d.getDate() + ', ' + d.getFullYear();
  };

  // Sum a numeric field across all rows (KPI band: Total Ordered Amount / Total Received).
  PageModule.prototype.kpiSum = function (arr, field) {
    if (!arr || !arr.length) return 0;
    var total = 0;
    for (var i = 0; i < arr.length; i++) {
      var v = arr[i] ? Number(arr[i][field]) : 0;
      if (!isNaN(v)) total += v;
    }
    return Math.round(total * 100) / 100;
  };

  // Count distinct non-empty values of a field (KPI band: Distinct Requisitions).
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

  // ── Class-based semantic pills (bound via :class — :style strings don't apply here) ──
  // Line Status: green = approved/open/received/closed/complete; amber = pending/in process/partial;
  //   red = cancelled/rejected; grey = default.
  PageModule.prototype.statusClass = function (v) {
    var s = String(v || '').toLowerCase();
    var c = 'pr-pill-grey';
    if (/cancel|reject/.test(s)) c = 'pr-pill-red';
    else if (/approv|open|receiv|closed|complete/.test(s)) c = 'pr-pill-green';
    else if (/pending|in process|partial/.test(s)) c = 'pr-pill-amber';
    return 'pr-pill ' + c;
  };

  // Line Type: Goods = blue, Services = purple (default blue).
  PageModule.prototype.lineTypeClass = function (v) {
    return 'pr-pill ' + (String(v || '').toLowerCase().indexOf('serv') !== -1 ? 'pr-pill-purple' : 'pr-pill-blue');
  };

  return PageModule;
});
