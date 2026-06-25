/* Copyright (c) 2026, Oracle and/or its affiliates */
define([
  'ojs/ojrowdatagridprovider',
  'ojs/ojarraydataprovider'
], function (RowDataGridProvider, ArrayDataProvider) {
  'use strict';

  var PageModule = function PageModule() {};

  // ── Read-only data-grid (parity with the Plan page; Execution lines are not inline-editable —
  //    PR/PO/Negotiation are created via the drawers). Column order = DG_FIELDS = cellTemplate
  //    columnIndex order. Pills: 3 line_type, 16 supply_plan_initiated, 26 status. Dates: 23-25. ──
  // Column ORDER mirrors the OLD app's execute table (Status sits mid-grid at index 13, next to the
  // doc columns — not buried last). Pills: 3 line_type, 13 status, 26 supply_plan_initiated.
  // Semibold: 6 item_desc. Dates: 22/23/24. Keep DG_FIELDS, columnHeaderStyle widths and the
  // cellTemplate index conditions in lock-step whenever this order changes (PR-032 lesson).
  var DG_FIELDS = [
    'plan_line_number', 'task_number', 'task_name', 'line_type', 'item_number', 'tag_number',
    'item_desc', 'item_category', 'planned_quantity', 'order_quantity', 'uom', 'lead_time',
    'acquisition_strategy_objective', 'status', 'negotiation', 'purchase_requisition', 'purchase_order',
    'total_ordered_quantity', 'remaining_quantity', 'buyer', 'inv_org_name', 'destination_type',
    'planned_start_date', 'planned_finish_date', 'requested_delivery_date', 'expenditure_type', 'supply_plan_initiated'
  ];
  var DG_HEADERS = [
    'Plan Line #', 'Task Number', 'Task Name', 'Line Type', 'Item', 'Tag Number',
    'Item Description', 'Category', 'Planned Qty', 'Order Qty', 'UOM', 'Lead Time',
    'Strategy Objective', 'Status', 'Negotiation', 'Requisition', 'Purchase Order',
    'Total Ordered Qty', 'Remaining Qty', 'Buyer', 'Inventory Organization', 'Destination Type',
    'Planned Start Date', 'Planned Finish Date', 'Requested Delivery Date', 'Expenditure Type', 'Supply Plan Initiated'
  ];

  // Build the RowDataGridProvider over the execution rows (verified equiprite/Plan pattern:
  // new RowDataGridProvider.RowDataGridProvider(new ArrayDataProvider(...))).
  PageModule.prototype.initExecGridData = function (rows) {
    var data = Array.isArray(rows) ? rows : [];
    var adp = new ArrayDataProvider(data, { keyAttributes: 'execute_id' });
    return new RowDataGridProvider.RowDataGridProvider(adp, {
      columns: { databody: DG_FIELDS },
      columnHeaders: { column: DG_HEADERS.map(function (h) { return { data: h }; }) }
    });
  };

  // ── Drawer line grids (PR / PO / Negotiation): small read-only data-grids so the drawers use
  //    the SAME grid structure as the main page (no oj-table). PR/PO carry a Price column;
  //    Negotiation doesn't. Keyed by row index (@index) so staged lines never collide. ──
  var LINE_FIELDS_PRICE = ['item_number', 'item_desc', 'order_quantity', 'uom', 'po_price_entered'];
  var LINE_HEADERS_PR = ['Item', 'Description', 'Order Qty', 'UOM', 'Price'];
  var LINE_FIELDS_NEG = ['item_number', 'item_desc', 'order_quantity', 'uom'];
  var LINE_HEADERS_NEG = ['Item', 'Description', 'Est. Qty', 'UOM'];
  PageModule.prototype.initLineGridData = function (rows, kind) {
    var data = Array.isArray(rows) ? rows : [];
    var adp = new ArrayDataProvider(data, { keyAttributes: '@index' });
    var fields = kind === 'neg' ? LINE_FIELDS_NEG : LINE_FIELDS_PRICE;
    var headers = kind === 'neg' ? LINE_HEADERS_NEG : LINE_HEADERS_PR;
    return new RowDataGridProvider.RowDataGridProvider(adp, {
      columns: { databody: fields },
      columnHeaders: { column: headers.map(function (h) { return { data: h }; }) }
    });
  };
  // Per-column widths for the drawer line grids (so headers/cells aren't clipped). index 4 = Price (PR/PO only).
  PageModule.prototype.lineColStyle = function (headerContext) {
    var w = { 0: 'width:150px', 1: 'width:260px', 2: 'width:120px', 3: 'width:90px', 4: 'width:120px' };
    return w[headerContext.index] || 'width:140px';
  };
  // Order Qty (column index 2) is the only EDITABLE cell in the drawer line grids — the old app let
  // users type the order/est quantity per line. All other columns stay read-only.
  PageModule.prototype.lineCellEditable = function (cellContext) {
    var col = (cellContext && cellContext.indexes) ? cellContext.indexes.column : -1;
    return col === 2 ? 'enable' : 'disable';
  };
  // Write the edited Order Qty back to the staged line array (cell.item.data.data is a scalar copy,
  // so the two-way editor binding alone wouldn't reach the row the create chains read). kind picks the array.
  PageModule.prototype.onLineEditEnd = function (event, $page, kind) {
    try {
      var cc = event && event.detail && event.detail.cellContext;
      if (!cc || !cc.indexes || cc.indexes.column !== 2) return;
      var el = (event.target && event.target.querySelector) ? event.target.querySelector('.editable') : null;
      var v = (el && el.value != null && el.value !== '') ? Number(el.value) : (cc.data ? Number(cc.data.data) : NaN);
      if (isNaN(v)) return;
      var arrName = kind === 'pr' ? 'prLinesArray' : (kind === 'neg' ? 'negLinesArray' : 'poLinesArray');
      var rows = ($page && $page.variables[arrName]) || [];
      if (rows[cc.indexes.row]) { rows[cc.indexes.row].order_quantity = v; }
    } catch (e) { /* tolerate */ }
  };

  // Header label for the columnHeaderTemplate (context has no .index; label at item.data.data).
  PageModule.prototype.hdrText = function (header) {
    try { return header.item.data.data; } catch (e) { return ''; }
  };

  // Per-column width so headers aren't clipped (oj-data-grid defaults are too narrow). Keyed by
  // headerContext.index — sized to each DG_HEADERS label.
  PageModule.prototype.columnHeaderStyle = function (headerContext) {
    var w = {
      0: 'width:120px', 1: 'width:150px', 2: 'width:190px', 3: 'width:130px', 4: 'width:180px',
      5: 'width:140px', 6: 'width:240px', 7: 'width:180px', 8: 'width:130px', 9: 'width:120px',
      10: 'width:90px', 11: 'width:120px', 12: 'width:190px', 13: 'width:160px', 14: 'width:150px',
      15: 'width:150px', 16: 'width:160px', 17: 'width:170px', 18: 'width:150px', 19: 'width:180px',
      20: 'width:220px', 21: 'width:170px', 22: 'width:180px', 23: 'width:180px', 24: 'width:220px',
      25: 'width:180px', 26: 'width:200px'
    };
    return w[headerContext.index] || 'width:160px';
  };

  // ── Client-side column sort (clickable header rebuilds the provider sorted) ──
  PageModule.prototype.fieldForHeader = function (header) {
    var i = DG_HEADERS.indexOf(this.hdrText(header));
    return i >= 0 ? DG_FIELDS[i] : '';
  };
  PageModule.prototype.sortExecByHeader = function (header, $page) {
    var i = DG_HEADERS.indexOf(this.hdrText(header));
    if (i >= 0) this.sortExec(i, $page);
  };
  PageModule.prototype.sortExec = function (index, $page) {
    var field = DG_FIELDS[index];
    if (!field || !$page) return;
    var dir = ($page.variables.execSortField === field && $page.variables.execSortDir === 'asc') ? 'desc' : 'asc';
    var numeric = (field === 'planned_quantity' || field === 'order_quantity' || field === 'total_ordered_quantity' || field === 'remaining_quantity' || field === 'lead_time' || field === 'line_number' || field === 'plan_line_number');
    var rows = ($page.variables.execLinesArray || []).slice();
    rows.sort(function (a, b) {
      var av = a ? a[field] : null, bv = b ? b[field] : null;
      if (numeric) { av = Number(av) || 0; bv = Number(bv) || 0; return dir === 'asc' ? av - bv : bv - av; }
      av = (av == null ? '' : String(av)).toLowerCase();
      bv = (bv == null ? '' : String(bv)).toLowerCase();
      if (av < bv) return dir === 'asc' ? -1 : 1;
      if (av > bv) return dir === 'asc' ? 1 : -1;
      return 0;
    });
    $page.variables.execSortField = field;
    $page.variables.execSortDir = dir;
    $page.variables.execLinesArray = rows;
    $page.variables.execGridData = this.initExecGridData(rows);
  };

  // Export the current execution rows to CSV (client-side Blob; mirrors the Plan page Export).
  PageModule.prototype.exportExecCsv = function (rows) {
    rows = rows || [];
    var esc = function (v) { v = (v == null ? '' : String(v)); return '"' + v.replace(/"/g, '""') + '"'; };
    var out = [DG_HEADERS.map(esc).join(',')];
    rows.forEach(function (r) { out.push(DG_FIELDS.map(function (f) { return esc(r[f]); }).join(',')); });
    var csv = '﻿' + out.join('\r\n');
    var blob = new Blob([csv], { type: 'text/csv;charset=utf-8;' });
    var url = URL.createObjectURL(blob);
    var a = document.createElement('a');
    a.href = url; a.download = 'procurement-execution.csv'; a.style.display = 'none';
    document.body.appendChild(a); a.click(); document.body.removeChild(a);
    setTimeout(function () { URL.revokeObjectURL(url); }, 1500);
  };

  // Rows the user selected IN THE DATA-GRID, resolved from gridSelection row ranges (mirrors the
  // Plan page's gridRows). The data-grid has no row-key selection, so the bulk-action chains
  // (PR / PO / Negotiation / Initiate Supply Plan) resolve their target rows through this.
  PageModule.prototype.execSelectedRows = function (sel, rows) {
    rows = Array.isArray(rows) ? rows : [];
    var out = [], seen = {};
    if (Array.isArray(sel)) {
      sel.forEach(function (r) {
        if (!r || !r.startIndex) return;
        var sr = r.startIndex.row;
        var er = (r.endIndex && r.endIndex.row != null) ? r.endIndex.row : sr;
        if (er === -1) er = rows.length - 1;
        for (var i = sr; i <= er; i++) { if (rows[i] && !seen[i]) { seen[i] = 1; out.push(rows[i]); } }
      });
    }
    return out;
  };

  // Build the full Forecast FBDI payload the OIC integration (PDSC_PAAS_EXT/FORECAST_FBDI_INT)
  // expects — ported from the original buildPayload (every ScpForecast column, empty unless the
  // dialog supplies it). `form` = supplyPlanForm (SourceSystemCode/DemandClass/BucketType/
  // ForecastDesignator); `rows` = the selected execution lines.
  PageModule.prototype.buildForecastPayload = function (form, rows) {
    form = form || {};
    rows = Array.isArray(rows) ? rows : [];
    return {
      items: rows.map(function (row) {
        return {
          SR_INSTANCE_CODE: form.SourceSystemCode || 'FUSION',
          SUB_INVENTORY_CODE: '',
          ITEM_NAME: row.item_number,
          GLOBAL_ATTRIBUTE_CHAR21: '', GLOBAL_ATTRIBUTE_CHAR22: '', GLOBAL_ATTRIBUTE_CHAR23: '',
          DISABLE_DATE: '',
          GLOBAL_ATTRIBUTE_NUMBER25: '', FORECAST_PRIORITY: '',
          GLOBAL_ATTRIBUTE_NUMBER24: '', GLOBAL_ATTRIBUTE_NUMBER23: '', GLOBAL_ATTRIBUTE_NUMBER22: '', GLOBAL_ATTRIBUTE_NUMBER21: '',
          FORECAST_TYPE: '',
          GLOBAL_ATTRIBUTE_NUMBER20: '',
          DEMAND_CLASS: form.DemandClass || '',
          USING_REQUIREMENT_QUANTITY: '', FORECAST_MAD: '', FORECAST_AVG_INTERARRIVAL_TIME: '',
          CUSTOMER_SITE_CODE: '',
          ORGANIZATION_CODE: row.organization_code || row.inv_org_name || '',
          USING_ASSEMBLY_ITEM_NAME: '',
          BUCKET_TYPE: form.BucketType || 'Weekly',
          FORECAST_MAPE: '',
          GLOBAL_ATTRIBUTE_NUMBER19: '', GLOBAL_ATTRIBUTE_NUMBER18: '', GLOBAL_ATTRIBUTE_NUMBER17: '',
          ZONE_NAME: '',
          GLOBAL_ATTRIBUTE_NUMBER16: '', GLOBAL_ATTRIBUTE_NUMBER15: '',
          CUSTOMER_NAME: '',
          GLOBAL_ATTRIBUTE_NUMBER14: '', GLOBAL_ATTRIBUTE_NUMBER13: '', GLOBAL_ATTRIBUTE_NUMBER12: '',
          FORECAST_INTERMIT_DEMAND_FLAG: '',
          GLOBAL_ATTRIBUTE_NUMBER11: '',
          USING_ASSEMBLY_DEMAND_DATE: '',
          FORECAST_DESIGNATOR: form.ForecastDesignator || '',
          ZONE_TYPE: '',
          EXECUTE_ID: row.execute_id
        };
      })
    };
  };

  // Count rows whose field is truthy (for the KPI band: # with a requisition / PO / negotiation).
  PageModule.prototype.countTruthy = function (arr, field) {
    if (!arr || !arr.length) return 0;
    var n = 0;
    for (var i = 0; i < arr.length; i++) { if (arr[i] && arr[i][field]) n++; }
    return n;
  };

  // ── Class-based semantic pills (bound via :class — :style strings don't apply here) ──
  // Status: blue = PO created, green = received/done, amber = requisitioned/negotiation, grey = ready/new.
  PageModule.prototype.statusClass = function (status) {
    var s = String(status || '').toLowerCase();
    var c = 'pr-pill-grey';
    if (/po created|purchase order|po /.test(s)) c = 'pr-pill-blue';
    else if (/receiv|complete|closed|done|approv|success/.test(s)) c = 'pr-pill-green';
    else if (/cancel|reject|error|fail|hold|overdue/.test(s)) c = 'pr-pill-red';
    else if (/requisition|negotiat|process|progress|submit|pending|partial/.test(s)) c = 'pr-pill-amber';
    return 'pr-pill ' + c;
  };

  // Line Type: Services = purple, Goods (default) = blue.
  PageModule.prototype.lineTypeClass = function (v) {
    return 'pr-pill ' + (String(v || '').toLowerCase().indexOf('serv') === 0 ? 'pr-pill-purple' : 'pr-pill-blue');
  };

  // Yes/No flag (Supply Plan Initiated): Yes = green, No/blank = grey.
  PageModule.prototype.yesNoClass = function (v) {
    return 'pr-pill ' + (String(v || '').toLowerCase() === 'yes' ? 'pr-pill-green' : 'pr-pill-grey');
  };

  // Format an ISO/date string to "MON D, YYYY" (matches the Plan page); '' for null.
  PageModule.prototype.formatDate = function (dateStr) {
    if (!dateStr) return '';
    var d = new Date(dateStr);
    if (isNaN(d.getTime())) return dateStr;
    var months = ['JAN', 'FEB', 'MAR', 'APR', 'MAY', 'JUN', 'JUL', 'AUG', 'SEP', 'OCT', 'NOV', 'DEC'];
    return months[d.getMonth()] + ' ' + d.getDate() + ', ' + d.getFullYear();
  };

  return PageModule;
});
