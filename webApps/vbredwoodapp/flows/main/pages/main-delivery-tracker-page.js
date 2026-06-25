/* Copyright (c) 2026, Oracle and/or its affiliates */
define([
  'ojs/ojrowdatagridprovider',
  'ojs/ojarraydataprovider'
], function (RowDataGridProvider, ArrayDataProvider) {
  'use strict';

  var PageModule = function PageModule() {};

  // ── Read-only data-grid (parity with the Plan / Execution / Cost Tracker pages — never ship an
  //    oj-table on a "done" page). Column ORDER = DG_FIELDS = cellTemplate columnIndex order. Special
  //    cells: 3 item_description (semibold), 5 line_status (pill), 8 document_status (pill),
  //    24 action_status (pill), 13/14/15/16/17/18/19/20/22/25 (dates). Keep DG_FIELDS / DG_HEADERS /
  //    the cellTemplate index conditions in lock-step if the order changes. The width map is
  //    order-INDEPENDENT (computed from the header label length) so reordering can't leave a stale
  //    per-index width. ──
  var DG_FIELDS = [
    'plan_task_number', 'plan_task_name', 'item_number', 'item_description', 'line_type',
    'line_status', 'plan_buyer', 'po_number', 'document_status', 'business_unit', 'supplier',
    'supplier_site', 'currency_code', 'po_creation_date', 'submit_date', 'approved_date',
    'revised_date', 'need_by_date', 'promised_date', 'requested_ship_date', 'promised_ship_date',
    'action_details', 'planned_date', 'assignee', 'action_status', 'actual_date', 'outcome_remarks'
  ];
  var DG_HEADERS = [
    'Task Number', 'Task Name', 'Item', 'Item Description', 'Line Type',
    'Line Status', 'Buyer', 'PO Number', 'Status', 'Business Unit', 'Supplier',
    'Supplier Site', 'Currency', 'PO Creation Date', 'Submit Date', 'Approved Date',
    'Revised Date', 'Requested Delivery Date', 'Promised Date', 'Requested Ship Date', 'Promised Ship Date',
    'Action Details', 'Planned Date', 'Assignee', 'Action Status', 'Actual Date', 'Outcome/Remarks'
  ];
  // No price/quantity columns on the delivery tracker -> no right-aligned numeric fields.
  var NUMERIC = {};

  // Build the RowDataGridProvider over the delivery rows (verified equiprite/Plan pattern:
  // new RowDataGridProvider.RowDataGridProvider(new ArrayDataProvider(...))). Delivery lines have no
  // single guaranteed-unique id here, so key by row @index (read-only grid — rebuilt on reload/sort).
  PageModule.prototype.initDeliveryGridData = function (rows) {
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
  PageModule.prototype.sortDeliveryByHeader = function (header, $page) {
    var i = DG_HEADERS.indexOf(this.hdrText(header));
    if (i >= 0) this.sortDelivery(i, $page);
  };
  PageModule.prototype.sortDelivery = function (index, $page) {
    var field = DG_FIELDS[index];
    if (!field || !$page) return;
    var dir = ($page.variables.deliverySortField === field && $page.variables.deliverySortDir === 'asc') ? 'desc' : 'asc';
    var numeric = !!NUMERIC[field];
    var rows = ($page.variables.deliveryArray || []).slice();
    rows.sort(function (a, b) {
      var av = a ? a[field] : null, bv = b ? b[field] : null;
      if (numeric) { av = Number(av) || 0; bv = Number(bv) || 0; return dir === 'asc' ? av - bv : bv - av; }
      av = (av == null ? '' : String(av)).toLowerCase();
      bv = (bv == null ? '' : String(bv)).toLowerCase();
      if (av < bv) return dir === 'asc' ? -1 : 1;
      if (av > bv) return dir === 'asc' ? 1 : -1;
      return 0;
    });
    $page.variables.deliverySortField = field;
    $page.variables.deliverySortDir = dir;
    $page.variables.deliveryArray = rows;
    $page.variables.deliveryGridData = this.initDeliveryGridData(rows);
  };

  // Distinct non-empty value count for a field (KPI band: Distinct POs / Suppliers).
  PageModule.prototype.distinctCount = function (arr, field) {
    if (!arr || !arr.length) return 0;
    var seen = Object.create(null);
    var n = 0;
    for (var i = 0; i < arr.length; i++) {
      var v = arr[i] && arr[i][field];
      if (v != null && v !== '') {
        var k = String(v);
        if (!seen[k]) { seen[k] = 1; n++; }
      }
    }
    return n;
  };

  // Open Lines = lines whose line_status is not closed/received (KPI band).
  PageModule.prototype.openLineCount = function (arr) {
    if (!arr || !arr.length) return 0;
    var n = 0;
    for (var i = 0; i < arr.length; i++) {
      var s = String((arr[i] && arr[i].line_status) || '').toLowerCase();
      if (!/clos|receiv/.test(s)) n++;
    }
    return n;
  };

  // ── Class-based semantic pill (bound via :class — :style strings don't apply here) ──
  // Reused for document_status / line_status / action_status:
  //   green = approved/open/received/complete/done, amber = in process/pending/incomplete/submitted,
  //   red = cancelled/rejected/hold/overdue, grey = default.
  PageModule.prototype.statusClass = function (v) {
    var s = String(v || '').toLowerCase();
    var c = 'pr-pill-grey';
    if (/cancel|reject|hold|overdue/.test(s)) c = 'pr-pill-red';
    else if (/in process|in progress|pending|incomplete|submit/.test(s)) c = 'pr-pill-amber';
    else if (/approv|open|receiv|complete|done/.test(s)) c = 'pr-pill-green';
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

  return PageModule;
});
