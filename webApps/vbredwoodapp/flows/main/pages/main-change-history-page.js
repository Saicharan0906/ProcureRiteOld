/* Copyright (c) 2026, Oracle and/or its affiliates */
define([
  'ojs/ojrowdatagridprovider',
  'ojs/ojarraydataprovider'
], function (RowDataGridProvider, ArrayDataProvider) {
  'use strict';

  var PageModule = function PageModule() {};

  // ── Read-only data-grid (parity with the Plan / Execution / Cost Tracker pages — never ship an
  //    oj-table on a "done" page). Column ORDER = DG_FIELDS = cellTemplate columnIndex order.
  //    Special cells: 1 item_desc (semibold), 6 line_type (pill), 7 status (pill),
  //    15 critical_flag (pill), 18 modified_value (wrapped text). Keep DG_FIELDS / DG_HEADERS /
  //    the cellTemplate index conditions in lock-step if the order changes. The width map is
  //    order-INDEPENDENT (computed from the header label length) so reordering can't leave a
  //    stale per-index width. ──
  var DG_FIELDS = [
    'item_number', 'item_desc', 'item_category', 'task_number', 'task_name',
    'expenditure_type', 'line_type', 'status', 'buyer', 'planned_quantity',
    'uom', 'planned_cost', 'currency_code', 'project_number', 'inv_org_name',
    'critical_flag', 'destination_type', 'updated_by', 'modified_value'
  ];
  var DG_HEADERS = [
    'Item', 'Item Description', 'Item Category', 'Task Number', 'Task Name',
    'Expenditure Type', 'Line Type', 'Status', 'Buyer', 'Planned Quantity',
    'UOM', 'Planned Cost', 'Currency', 'Project Number', 'Inventory Organization',
    'Critical Flag', 'Destination Type', 'Updated By User', 'Modified Value'
  ];
  var NUMERIC = {
    planned_quantity: 1, planned_cost: 1
  };

  // Build the RowDataGridProvider over the audit rows (verified equiprite/Plan pattern:
  // new RowDataGridProvider.RowDataGridProvider(new ArrayDataProvider(...))). Audit rows have no
  // single unique id, so key by row @index (read-only grid — rebuilt on every reload/sort).
  PageModule.prototype.initAuditGridData = function (rows) {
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
  PageModule.prototype.sortAuditByHeader = function (header, $page) {
    var i = DG_HEADERS.indexOf(this.hdrText(header));
    if (i >= 0) this.sortAudit(i, $page);
  };
  PageModule.prototype.sortAudit = function (index, $page) {
    var field = DG_FIELDS[index];
    if (!field || !$page) return;
    var dir = ($page.variables.auditSortField === field && $page.variables.auditSortDir === 'asc') ? 'desc' : 'asc';
    var numeric = !!NUMERIC[field];
    var rows = ($page.variables.auditLinesArray || []).slice();
    rows.sort(function (a, b) {
      var av = a ? a[field] : null, bv = b ? b[field] : null;
      if (numeric) { av = Number(av) || 0; bv = Number(bv) || 0; return dir === 'asc' ? av - bv : bv - av; }
      av = (av == null ? '' : String(av)).toLowerCase();
      bv = (bv == null ? '' : String(bv)).toLowerCase();
      if (av < bv) return dir === 'asc' ? -1 : 1;
      if (av > bv) return dir === 'asc' ? 1 : -1;
      return 0;
    });
    $page.variables.auditSortField = field;
    $page.variables.auditSortDir = dir;
    $page.variables.auditLinesArray = rows;
    $page.variables.auditGridData = this.initAuditGridData(rows);
  };

  // Count distinct non-empty values of a field (KPI band: Distinct Items / Updaters).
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

  // Count rows where field === target (KPI band: Critical = critical_flag === 'Yes').
  PageModule.prototype.count = function (arr, field, target) {
    if (!arr || !arr.length) return 0;
    var n = 0;
    for (var i = 0; i < arr.length; i++) {
      if (arr[i] && String(arr[i][field]) === String(target)) n++;
    }
    return n;
  };

  // ── Class-based semantic pills (bound via :class — :style strings don't apply here) ──
  // Status pill: green = ready/approved/complete; amber = draft/pending/process/requisition/
  // negotiation; red = cancel/reject/error; grey = default.
  PageModule.prototype.statusClass = function (v) {
    var s = String(v || '').toLowerCase();
    var c = 'pr-pill-grey';
    if (/cancel|reject|error|fail/.test(s)) c = 'pr-pill-red';
    else if (/ready|approv|complete|closed|done|success/.test(s)) c = 'pr-pill-green';
    else if (/draft|pending|process|requisition|negotiation|progress|submit|hold|partial/.test(s)) c = 'pr-pill-amber';
    return 'pr-pill ' + c;
  };

  // Line Type pill: Goods = blue, Services = purple, default = grey.
  PageModule.prototype.lineTypeClass = function (v) {
    var s = String(v || '').toLowerCase();
    var c = 'pr-pill-grey';
    if (/good/.test(s)) c = 'pr-pill-blue';
    else if (/service/.test(s)) c = 'pr-pill-purple';
    return 'pr-pill ' + c;
  };

  // Critical Flag pill: Yes = red, No = green, default = grey.
  PageModule.prototype.criticalClass = function (v) {
    var s = String(v || '').toLowerCase();
    var c = 'pr-pill-grey';
    if (s === 'yes' || s === 'y') c = 'pr-pill-red';
    else if (s === 'no' || s === 'n') c = 'pr-pill-green';
    return 'pr-pill ' + c;
  };

  return PageModule;
});
