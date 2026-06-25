/* Copyright (c) 2026, Oracle and/or its affiliates */
define([
  'ojs/ojrowdatagridprovider',
  'ojs/ojarraydataprovider'
], function (RowDataGridProvider, ArrayDataProvider) {
  'use strict';

  var PageModule = function PageModule() {};

  // ── Read-only data-grid (parity with the Plan / Execution / Cost Tracker pages — never ship an
  //    oj-table on a "done" page). Column ORDER = DG_FIELDS = cellTemplate columnIndex order. Special
  //    cells: 1 line_type (pill), 3 item_description (semibold), 11 line_status (pill),
  //    13 rate_date (date), 17 need_by_date (date). Keep DG_FIELDS / DG_HEADERS / the cellTemplate
  //    index conditions in lock-step if the order changes. The width map is order-INDEPENDENT
  //    (computed from the header label length) so reordering can't leave a stale per-index width. ──
  var DG_FIELDS = [
    'line_number', 'line_type', 'item_number', 'item_description', 'item_revision',
    'category_name', 'unspsc_code', 'quantity', 'uom_code', 'unit_price',
    'distribution_amount', 'line_status', 'rate_type', 'rate_date', 'rate',
    'sales_order_number', 'created_by', 'need_by_date', 'supplier_duns', 'suggested_supplier_item_number',
    'supplier_ref_number', 'deliver_to_location', 'charge_account'
  ];
  var DG_HEADERS = [
    'Line Number', 'Line Type', 'Item', 'Item Description', 'Item Revision',
    'Category Name', 'UNSPSC', 'Quantity', 'UOM Code', 'Unit Price',
    'Distribution Amount', 'Line Status', 'Conversion Rate Type', 'Conversion Rate Date', 'Conversion Rate',
    'Sales Order', 'Requestor', 'Requested Delivery Date', 'Suggested Supplier', 'Supplier Item',
    'Supplier Ref Number', 'Deliver to Location', 'Charge Account'
  ];
  var NUMERIC = {
    quantity: 1, unit_price: 1, distribution_amount: 1, rate: 1
  };

  // Build the RowDataGridProvider over the requisition rows (verified equiprite/Plan pattern:
  // new RowDataGridProvider.RowDataGridProvider(new ArrayDataProvider(...))). Requisition lines have
  // no single unique id, so key by row @index (read-only grid — rebuilt on every reload/sort).
  PageModule.prototype.initReqGridData = function (rows) {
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
  PageModule.prototype.sortReqByHeader = function (header, $page) {
    var i = DG_HEADERS.indexOf(this.hdrText(header));
    if (i >= 0) this.sortReq(i, $page);
  };
  PageModule.prototype.sortReq = function (index, $page) {
    var field = DG_FIELDS[index];
    if (!field || !$page) return;
    var dir = ($page.variables.reqSortField === field && $page.variables.reqSortDir === 'asc') ? 'desc' : 'asc';
    var numeric = !!NUMERIC[field];
    var rows = ($page.variables.reqLinesArray || []).slice();
    rows.sort(function (a, b) {
      var av = a ? a[field] : null, bv = b ? b[field] : null;
      if (numeric) { av = Number(av) || 0; bv = Number(bv) || 0; return dir === 'asc' ? av - bv : bv - av; }
      av = (av == null ? '' : String(av)).toLowerCase();
      bv = (bv == null ? '' : String(bv)).toLowerCase();
      if (av < bv) return dir === 'asc' ? -1 : 1;
      if (av > bv) return dir === 'asc' ? 1 : -1;
      return 0;
    });
    $page.variables.reqSortField = field;
    $page.variables.reqSortDir = dir;
    $page.variables.reqLinesArray = rows;
    $page.variables.reqGridData = this.initReqGridData(rows);
  };

  // Format an ISO/date string to "MON D, YYYY"; '' for null.
  PageModule.prototype.formatDate = function (dateStr) {
    if (!dateStr) return '';
    var d = new Date(dateStr);
    if (isNaN(d.getTime())) return dateStr;
    var months = ['JAN', 'FEB', 'MAR', 'APR', 'MAY', 'JUN', 'JUL', 'AUG', 'SEP', 'OCT', 'NOV', 'DEC'];
    return months[d.getMonth()] + ' ' + d.getDate() + ', ' + d.getFullYear();
  };

  // Sum a numeric field across all rows (KPI band: Total Quantity / Total Amount).
  PageModule.prototype.kpiSum = function (arr, field) {
    if (!arr || !arr.length) return 0;
    var total = 0;
    for (var i = 0; i < arr.length; i++) {
      var v = arr[i] ? Number(arr[i][field]) : 0;
      if (!isNaN(v)) total += v;
    }
    return Math.round(total * 100) / 100;
  };

  // ── Class-based semantic pill for line_status (bound via :class) ──
  //   green = approved/open/complete; amber = pending/incomplete/in process;
  //   red = cancelled/rejected; grey = default.
  PageModule.prototype.statusClass = function (v) {
    var s = String(v || '').toLowerCase();
    var c = 'pr-pill-grey';
    if (/cancel|reject|error|fail/.test(s)) c = 'pr-pill-red';
    else if (/approv|open|complete|closed|done|success/.test(s)) c = 'pr-pill-green';
    else if (/pending|incomplete|in process|process|partial|progress|submit|hold/.test(s)) c = 'pr-pill-amber';
    return 'pr-pill ' + c;
  };

  // ── Class-based semantic pill for line_type ──
  //   Goods = blue; Services = purple; grey = default.
  PageModule.prototype.lineTypeClass = function (v) {
    var s = String(v || '').toLowerCase();
    var c = 'pr-pill-grey';
    if (/good/.test(s)) c = 'pr-pill-blue';
    else if (/service/.test(s)) c = 'pr-pill-purple';
    return 'pr-pill ' + c;
  };

  return PageModule;
});
