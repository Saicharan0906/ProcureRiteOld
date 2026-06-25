/* Copyright (c) 2026, Oracle and/or its affiliates */
define([
  'ojs/ojrowdatagridprovider',
  'ojs/ojarraydataprovider',
  'vb/BusinessObjectsTransforms'
], function (RowDataGridProvider, ArrayDataProvider, BOTransforms) {
  'use strict';

  var PageModule = function PageModule() {
    // cellEdit state for the editable data-grid (see onBeforeEdit / onBeforeEditEnd).
    this.editingInProgress = false;
    this.bufferedRowData = null;
  };

  // ── Build the data-grid provider (mirrors the verified equiprite pattern) ──
  // Plain ojs/ojarraydataprovider over the rows array (NOT vb ArrayDataProvider2),
  // wrapped by RowDataGridProvider.RowDataGridProvider (note the property — the module
  // exports an object). Column order MUST match the cellTemplate columnIndex bindings.
  PageModule.prototype.initPlanGridData = function (rows) {
    var data = Array.isArray(rows) ? rows : [];
    var adp = new ArrayDataProvider(data, { keyAttributes: 'plan_id' });
    // Build the grid from the module-level DG_FIELDS / DG_HEADERS (the full 24-column set) so the
    // provider's databody order stays in lock-step with the cellTemplate columnIndex bindings.
    return new RowDataGridProvider.RowDataGridProvider(adp, {
      columns: { databody: DG_FIELDS },
      columnHeaders: { column: DG_HEADERS.map(function (h) { return { data: h }; }) }
    });
  };

  // ── Editable data-grid: column index -> editability + type ──────────────────
  // Indexes MUST match dataColumnNames (page.json) and the column order built in
  // initPlanGrid.js. Read-only columns: 0 line_number, 1 task_number, 2 task_name,
  // 3 item_number. Everything else is editable.
  var DG_READONLY = { 0: true, 1: true, 2: true, 3: true, 10: true, 24: true }; // ids + UOM + Item On Hand (derived)
  var DG_NUMBER = { 9: true, 11: true, 24: true };  // planned_quantity, planned_cost, item_onhand
  var DG_DATE = { 20: true, 21: true, 22: true };   // start / finish / requested delivery

  // Column-index -> field name (MUST match initPlanGridData's databody + the cellTemplate).
  // Full column set (parity with the old plan page / Manage Columns allColumns).
  var DG_FIELDS = [
    'line_number', 'task_number', 'task_name', 'item_number', 'item_desc',
    'item_category', 'tag_number', 'critical_flag', 'line_type', 'planned_quantity',
    'uom', 'planned_cost', 'currency_code', 'buyer', 'supplier',
    'expenditure_type', 'acquisition_strategy_objective', 'inv_org_name', 'destination_type', 'enable_expediting',
    'planned_start_date', 'planned_finish_date', 'requested_delivery_date', 'status', 'item_onhand'
  ];
  var DG_HEADERS = [
    'Line #', 'Task Number', 'Task Name', 'Item Number', 'Item Description',
    'Item Category', 'Tag Number', 'Critical', 'Line Type', 'Planned Qty',
    'UOM', 'Planned Cost', 'Currency', 'Buyer', 'Supplier',
    'Expenditure Type', 'Strategy Objective', 'Inventory Organization', 'Destination Type', 'Enable Expediting',
    'Planned Start Date', 'Planned Finish Date', 'Requested Delivery Date', 'Status', 'Item On Hand'
  ];

  // Resolve a data-transfer range to concrete row/col bounds (-1 endIndex = "to the end").
  function dgRange(range, maxRow, maxCol) {
    return {
      sr: range.startIndex.row,
      sc: range.startIndex.column,
      er: range.endIndex.row === -1 ? maxRow : range.endIndex.row,
      ec: range.endIndex.column === -1 ? maxCol : range.endIndex.column
    };
  }

  // ── Manage Columns support ──────────────────────────────────────────────
  // Build the {id, headerText} list the collection-container's Manage Columns
  // dialog works with, from the full column definitions.
  PageModule.prototype.colMeta = function (all) {
    if (!all) return [];
    return all.map(function (c) { return { id: c.id, headerText: c.headerText }; });
  };

  // Return the oj-table column defs to render: the active columns (the ones the
  // user kept visible) in their chosen order. Re-evaluates whenever activeColumns
  // changes, so toggling/reordering in Manage Columns updates the grid.
  PageModule.prototype.visibleColumns = function (all, active) {
    if (!all) return [];
    if (!active || !active.length) return all;
    var byId = {};
    all.forEach(function (c) { byId[c.id] = c; });
    var out = [];
    active.forEach(function (a) { var c = byId[a && a.id]; if (c) out.push(c); });
    return out.length ? out : all;
  };

  PageModule.prototype.formatCurrency = function (amount, currency) {
    if (amount == null) return '';
    return (currency || 'USD') + ' ' + Number(amount).toLocaleString();
  };

  // Sum a numeric field across the rows array (for the KPI "Planned Value" card). Reactive:
  // re-evaluates whenever the bound planLinesAllArray changes.
  PageModule.prototype.kpiSum = function (arr, field) {
    if (!arr || !arr.length) return 0;
    var total = 0;
    for (var i = 0; i < arr.length; i++) {
      var v = Number(arr[i] && arr[i][field]);
      if (!isNaN(v)) total += v;
    }
    return total;
  };

  PageModule.prototype.formatDate = function (dateStr) {
    if (!dateStr) return '';
    var d = new Date(dateStr);
    var months = ['JAN', 'FEB', 'MAR', 'APR', 'MAY', 'JUN', 'JUL', 'AUG', 'SEP', 'OCT', 'NOV', 'DEC'];
    return months[d.getMonth()] + ' ' + d.getDate() + ', ' + d.getFullYear();
  };

  // ── Colored status pills (inline-styled — page CSS does not load reliably) ──
  function pill(kind) {
    var base = 'display:inline-block;padding:2px 10px;border-radius:12px;font-size:0.75rem;'
      + 'font-weight:600;line-height:1.5;white-space:nowrap;';
    var variants = {
      good: 'background:#e3f3e6;color:#15683a;',     // success  (green)
      warn: 'background:#fdecd2;color:#8a5300;',     // warning  (amber)
      bad: 'background:#fde7e7;color:#b3261e;',      // danger   (red)
      info: 'background:#e3eefc;color:#1a4f8a;',     // info     (blue)
      neutral: 'background:#eceff1;color:#5a6b7b;'   // neutral  (gray)
    };
    return base + (variants[kind] || variants.neutral);
  };

  // Map any plan-line status to a Redwood semantic badge color (not just Ready=green).
  PageModule.prototype.statusPill = function (status) {
    var s = String(status || '').toLowerCase();
    var kind = 'neutral';
    if (/ready|approv|complete|receiv|closed|done|success/.test(s)) kind = 'good';
    else if (/cancel|reject|error|fail|hold|overdue/.test(s)) kind = 'bad';
    else if (/process|progress|submit|pending|partial|review|negotiat|requisition/.test(s)) kind = 'warn';
    else if (/draft|new|open/.test(s)) kind = 'neutral';
    return pill(kind);
  };

  PageModule.prototype.criticalPill = function (critical) {
    if (String(critical || '').toLowerCase() === 'yes') return pill('bad');
    return 'color:#637387;';  // plain muted text for No/blank (only flag the critical ones)
  };

  // ── Class-based semantic pills (bound via :class — :style strings don't apply here) ──
  // Critical: Yes = red, No = green.
  PageModule.prototype.criticalClass = function (v) {
    return 'pr-pill ' + (String(v || '').toLowerCase() === 'yes' ? 'pr-pill-red' : 'pr-pill-green');
  };

  // Status: blue = PO created, green = done/ready/received, amber = in-progress,
  // red = cancelled/rejected/error, grey = draft/new.
  PageModule.prototype.statusClass = function (status) {
    var s = String(status || '').toLowerCase();
    var c = 'pr-pill-grey';
    if (/po created|purchase order|po /.test(s)) c = 'pr-pill-blue';
    else if (/ready|approv|complete|receiv|closed|done|success/.test(s)) c = 'pr-pill-green';
    else if (/cancel|reject|error|fail|hold|overdue/.test(s)) c = 'pr-pill-red';
    else if (/process|progress|submit|pending|partial|review|negotiat|requisition/.test(s)) c = 'pr-pill-amber';
    return 'pr-pill ' + c;
  };

  // Enable Expediting flag: Yes = green, No/blank = grey.
  PageModule.prototype.expeditingClass = function (v) {
    return 'pr-pill ' + (String(v || '').toLowerCase() === 'yes' ? 'pr-pill-green' : 'pr-pill-grey');
  };

  // Line Type: Services = purple, Goods (default) = blue.
  PageModule.prototype.lineTypeClass = function (v) {
    return 'pr-pill ' + (String(v || '').toLowerCase().indexOf('serv') === 0 ? 'pr-pill-purple' : 'pr-pill-blue');
  };

  // Destination Type: Inventory = blue, Expense (default) = grey.
  PageModule.prototype.destinationClass = function (v) {
    return 'pr-pill ' + (String(v || '').toLowerCase().indexOf('inv') === 0 ? 'pr-pill-blue' : 'pr-pill-grey');
  };

  // ── Editable data-grid (oj-data-grid, edit-mode="cellEdit") helpers ─────────

  // Column header width by index (header.column.style).
  PageModule.prototype.columnHeaderStyle = function (headerContext) {
    // Widths MUST track the current 25-column DG order so headers never wrap (paired with
    // white-space:nowrap in the columnHeaderTemplate). Index -> width.
    var widths = {
      0: 'width:110px', 1: 'width:150px', 2: 'width:190px', 3: 'width:170px', 4: 'width:240px',
      5: 'width:180px', 6: 'width:140px', 7: 'width:110px', 8: 'width:130px', 9: 'width:130px',
      10: 'width:90px', 11: 'width:140px', 12: 'width:120px', 13: 'width:170px', 14: 'width:200px',
      15: 'width:180px', 16: 'width:190px', 17: 'width:210px', 18: 'width:160px', 19: 'width:180px',
      20: 'width:180px', 21: 'width:200px', 22: 'width:220px', 23: 'width:130px', 24: 'width:140px'
    };
    return widths[headerContext.index] || 'width:160px';
  };

  PageModule.prototype.getHeaderClassName = function (headerContext) {
    return this._dgClassName(headerContext.index);
  };

  PageModule.prototype.getCellClassName = function (cellContext) {
    return this._dgClassName(cellContext.indexes.column);
  };

  PageModule.prototype._dgClassName = function (columnIndex) {
    if (DG_READONLY[columnIndex]) return 'oj-read-only';
    return '';
  };

  // Display formatting for navigation-mode number cells.
  PageModule.prototype.dgNumber = function (v) {
    if (v == null || v === '') return '';
    var n = Number(v);
    return isNaN(n) ? v : n.toLocaleString();
  };

  // Marks which cells are editable for edit-mode="cellEdit". WITHOUT this callback the grid
  // never enters edit mode (cells stay read-only) — this was why editing didn't work.
  // 'enable' for editable columns, 'disable' for read-only (Line #, Task #, Task Name, Item #).
  PageModule.prototype.cellEditable = function (cellContext) {
    var col = (cellContext && cellContext.indexes) ? cellContext.indexes.column : -1;
    return DG_READONLY[col] ? 'disable' : 'enable';
  };

  // Fires when a cell leaves edit mode: write the new value back into planLinesArray so the
  // edit actually persists. cell.item.data.data is a SCALAR COPY (not the live row), so the
  // two-way editor binding updates only the grid's cell — we must mirror it to the array row
  // (matched by the grid row index) for Save Changes' snapshot-diff to detect it.
  PageModule.prototype.onGridEditEnd = function (event, $page) {
    try {
      var cc = event && event.detail && event.detail.cellContext;
      if (!cc || !cc.indexes) return;
      var col = cc.indexes.column;
      if (DG_READONLY[col]) return;
      var field = DG_FIELDS[col];
      var rowIdx = cc.indexes.row;
      var el = (event.target && event.target.querySelector) ? event.target.querySelector('.editable') : null;
      var newVal = (el && el.value !== undefined) ? el.value : (cc.data ? cc.data.data : undefined);
      var rows = ($page && $page.variables.planLinesArray) || [];
      if (rows[rowIdx] && field) { rows[rowIdx][field] = newVal; }
    } catch (e) { /* tolerate */ }
  };

  // Fires when a cell enters edit mode. Prevent editing read-only columns; snapshot the row.
  PageModule.prototype.onBeforeEdit = function (event) {
    var colIndex = event.detail.cellContext.indexes.column;
    if (DG_READONLY[colIndex]) { event.preventDefault(); return; }
    this.editingInProgress = true;
    this.bufferedRowData = Object.assign({}, event.detail.cellContext.metadata.rowItem);
  };

  // Fires when a cell leaves edit mode. Validate, then write the new value into the
  // BufferingDataProvider so the edit is tracked (getSubmittableItems picks it up).
  PageModule.prototype.onBeforeEditEnd = function (event, bufferingDP, dataColumnNames) {
    if (event.detail.cancelEdit === false) {
      var editable = event.target.querySelector('.editable');
      if (editable) {
        if (typeof editable.validate === 'function') {
          editable.validate();
          if (editable.valid && editable.valid !== 'valid') { event.preventDefault(); return; }
        }
        var newValue = editable.value;
        var oldValue = event.detail.cellContext.data.data;
        var columnIndex = event.detail.cellContext.indexes.column;
        var dataColumn = dataColumnNames[columnIndex];

        // Extra business validation: planned_quantity / planned_cost must be >= 0.
        if (DG_NUMBER[columnIndex] && newValue != null && Number(newValue) < 0) {
          event.preventDefault();
          return;
        }

        if (newValue === oldValue) { this.editingInProgress = false; return; }

        if (this.bufferedRowData && this.bufferedRowData.data) {
          this.bufferedRowData.data[dataColumn] = newValue;
          event.detail.cellContext.data.data = this.bufferedRowData.data[dataColumn];
          if (bufferingDP && typeof bufferingDP.updateItem === 'function') {
            bufferingDP.updateItem(this.bufferedRowData);
          }
        }
      }
    }
    this.editingInProgress = false;
  };

  // Guards a Save while a cell edit is still committing.
  PageModule.prototype.isEditingCompleted = function () {
    var self = this;
    if (self.editingInProgress) {
      return new Promise(function (resolve, reject) {
        setTimeout(function () {
          if (self.editingInProgress) reject('error'); else resolve(true);
        }, 500);
      });
    }
    return true;
  };

  // Non-negative validator for number columns (planned_quantity / planned_cost).
  PageModule.prototype.nonNegativeValidator = function () {
    return {
      getHint: function () { return 'Value cannot be negative'; },
      validate: function (value) {
        if (value != null && Number(value) < 0) throw new Error('Value cannot be negative');
      }
    };
  };

  // ── Excel-style data transfer (copy / cut / paste / fill) ───────────────────
  // Adapted to our RowDataGridProvider: map the grid's cell ranges to planLinesArray
  // rows × DG_FIELDS, read/write the row objects (skipping read-only columns 0–3),
  // then rebuild the provider so the grid re-renders. Edits land in the same row
  // objects, so Save Changes (snapshot diff) still picks them up. Uses the browser
  // clipboard (requires HTTPS) with tab/newline-delimited text for Excel interop.

  PageModule.prototype._dgReadRange = function (rows, range) {
    var b = dgRange(range, rows.length - 1, DG_FIELDS.length - 1);
    var m = [];
    for (var i = b.sr; i <= b.er; i++) {
      var rr = [];
      for (var j = b.sc; j <= b.ec; j++) {
        var v = rows[i] ? rows[i][DG_FIELDS[j]] : '';
        rr.push(v == null ? '' : v);
      }
      m.push(rr);
    }
    return m;
  };

  PageModule.prototype._dgRebuild = function ($page) {
    $page.variables.planGridData = this.initPlanGridData($page.variables.planLinesArray || []);
  };

  PageModule.prototype.handleCopy = function (event, $page) {
    var rows = ($page && $page.variables.planLinesArray) || [];
    var matrix = this._dgReadRange(rows, event.detail.sourceRange);
    var tsv = matrix.map(function (r) { return r.join('\t'); }).join('\n');
    if (navigator.clipboard) navigator.clipboard.writeText(tsv);
  };

  PageModule.prototype.handleCut = function (event, $page) {
    var self = this;
    var rows = ($page && $page.variables.planLinesArray) || [];
    var matrix = this._dgReadRange(rows, event.detail.sourceRange);
    var tsv = matrix.map(function (r) { return r.join('\t'); }).join('\n');
    var clear = function () {
      var b = dgRange(event.detail.sourceRange, rows.length - 1, DG_FIELDS.length - 1);
      var dirty = false;
      for (var i = b.sr; i <= b.er; i++) {
        for (var j = b.sc; j <= b.ec; j++) {
          if (DG_READONLY[j] || !rows[i]) continue;
          if (String(rows[i][DG_FIELDS[j]] == null ? '' : rows[i][DG_FIELDS[j]]) !== '') { rows[i][DG_FIELDS[j]] = ''; dirty = true; }
        }
      }
      if (dirty) self._dgRebuild($page);
    };
    if (navigator.clipboard) navigator.clipboard.writeText(tsv).then(clear); else clear();
    return true;
  };

  PageModule.prototype.handlePaste = function (event, $page) {
    var self = this;
    var rows = ($page && $page.variables.planLinesArray) || [];
    var target = event.detail.targetRange;
    if (!navigator.clipboard) return false;
    return navigator.clipboard.readText().then(function (text) {
      var matrix = String(text).replace(/(\r\n|\n|\r)$/, '').split(/\r\n|\n|\r/g).map(function (l) { return l.split('\t'); });
      var pr = matrix.length, pc = matrix[0].length;
      var r0 = target.startIndex.row, c0 = target.startIndex.column;
      var rEnd = Math.min(r0 + pr - 1, rows.length - 1);
      var cEnd = Math.min(c0 + pc - 1, DG_FIELDS.length - 1);
      var dirty = false;
      for (var i = r0; i <= rEnd; i++) {
        for (var j = c0; j <= cEnd; j++) {
          if (DG_READONLY[j] || !rows[i]) continue;
          var val = matrix[(i - r0) % pr][(j - c0) % pc];
          if (String(rows[i][DG_FIELDS[j]] == null ? '' : rows[i][DG_FIELDS[j]]) !== String(val)) { rows[i][DG_FIELDS[j]] = val; dirty = true; }
        }
      }
      if (dirty) self._dgRebuild($page);
      return dirty;
    });
  };

  PageModule.prototype.handleFill = function (event, $page) {
    var rows = ($page && $page.variables.planLinesArray) || [];
    var src = this._dgReadRange(rows, event.detail.sourceRange);
    var t = dgRange(event.detail.targetRange, rows.length - 1, DG_FIELDS.length - 1);
    var fr = src.length, fc = src[0].length;
    var dirty = false;
    for (var i = t.sr; i <= t.er; i++) {
      for (var j = t.sc; j <= t.ec; j++) {
        if (DG_READONLY[j] || !rows[i]) continue;
        var val = src[Math.abs(i - t.sr) % fr][Math.abs(j - t.sc) % fc];
        if (String(rows[i][DG_FIELDS[j]] == null ? '' : rows[i][DG_FIELDS[j]]) !== String(val)) { rows[i][DG_FIELDS[j]] = val; dirty = true; }
      }
    }
    if (dirty) this._dgRebuild($page);
    return dirty;
  };

  // ── Client-side column sort (header.column.sortable doesn't drive our provider) ──
  // Column index -> field name, for the clickable header template.
  PageModule.prototype.colField = function (i) { return DG_FIELDS[i]; };

  // Header context in columnHeaderTemplate has NO .index — the label is at
  // header.item.data.data (per the verified app). Read it safely, and map the label
  // back to its field via DG_HEADERS (labels are unique).
  PageModule.prototype.hdrText = function (header) {
    var src = header && (header.item || header.asource);
    var d = src && src.data;
    if (d && typeof d === 'object' && d.data != null) return String(d.data);
    return (d != null) ? String(d) : '';
  };
  PageModule.prototype.fieldForHeader = function (header) {
    var i = DG_HEADERS.indexOf(this.hdrText(header));
    return i >= 0 ? DG_FIELDS[i] : '';
  };
  PageModule.prototype.sortPlanByHeader = function (header, $page) {
    var i = DG_HEADERS.indexOf(this.hdrText(header));
    if (i >= 0) this.sortPlan(i, $page);
  };

  // Sort planLinesArray by the clicked column (toggle asc/desc) and rebuild the grid.
  PageModule.prototype.sortPlan = function (index, $page) {
    var field = DG_FIELDS[index];
    if (!field || !$page) return;
    var dir = ($page.variables.planSortField === field && $page.variables.planSortDir === 'asc') ? 'desc' : 'asc';
    var numeric = (field === 'planned_quantity' || field === 'planned_cost' || field === 'line_number');
    var rows = ($page.variables.planLinesArray || []).slice();
    rows.sort(function (a, b) {
      var av = a ? a[field] : null, bv = b ? b[field] : null;
      if (numeric) { av = Number(av) || 0; bv = Number(bv) || 0; return dir === 'asc' ? av - bv : bv - av; }
      av = (av == null ? '' : String(av)).toLowerCase();
      bv = (bv == null ? '' : String(bv)).toLowerCase();
      if (av < bv) return dir === 'asc' ? -1 : 1;
      if (av > bv) return dir === 'asc' ? 1 : -1;
      return 0;
    });
    $page.variables.planSortField = field;
    $page.variables.planSortDir = dir;
    $page.variables.planLinesArray = rows;                       // reassign (reactivity)
    $page.variables.planGridData = this.initPlanGridData(rows);  // rebuild provider -> grid re-renders sorted
  };

  // ── Export the grid rows to a CSV file (opens in Excel) ─────────────────────
  // Client-side download via Blob + anchor — no backend. UTF-8 BOM so Excel reads
  // accents/symbols correctly. Exports the grid's visible columns (DG_FIELDS).
  PageModule.prototype.exportPlanCsv = function (rows) {
    rows = rows || [];
    var esc = function (v) {
      v = (v == null ? '' : String(v));
      return '"' + v.replace(/"/g, '""') + '"';
    };
    var out = [DG_HEADERS.map(esc).join(',')];
    rows.forEach(function (r) {
      out.push(DG_FIELDS.map(function (f) { return esc(r[f]); }).join(','));
    });
    var csv = '﻿' + out.join('\r\n');
    var blob = new Blob([csv], { type: 'text/csv;charset=utf-8;' });
    var url = URL.createObjectURL(blob);
    var a = document.createElement('a');
    a.href = url;
    a.download = 'procurement-plan.csv';
    a.style.display = 'none';
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    setTimeout(function () { URL.revokeObjectURL(url); }, 1500);
  };

  // ── Item LOV request filter: force a STARTS-WITH ($sw) query ──
  // Fusion itemsV2 rejects a leading-wildcard "contains" query (EGP-2775668) and requires
  // 3+ chars (EGP-2776154). VB's default text filter sends "contains" (%text%), which the
  // endpoint refuses — so the LOV returns nothing. This transform (wired to the itemSDP via
  // transforms.request.filter) rebuilds the typed text as a starts-with criterion, which
  // BOTransforms emits as the ADF q clause `ItemNumber LIKE 'PRO%'` that itemsV2 accepts.
  PageModule.prototype.processItemFilter = function (configuration, optionsParam, transformsContext) {
    var textValue = optionsParam && (optionsParam.text != null ? optionsParam.text : optionsParam.value);
    // Fusion itemsV2 q LIKE is CASE-SENSITIVE and rejects UPPER() in q. Item numbers are stored
    // uppercase, so uppercase the typed text -> "pro" and "PRO" both match "PROCUREAI...".
    var search = (textValue == null ? '' : String(textValue)).trim().toUpperCase();
    var attrs = transformsContext && transformsContext['vb-textFilterAttributes'];
    var options;
    if (search && attrs && attrs.length) {
      // Typed: starts-with ($sw) on the text attributes. This transform OWNS q (no base q in
      // uriParameters) so the search isn't clobbered by a conflicting base condition.
      var criteria = [];
      for (var i = 0; i < attrs.length; i++) {
        criteria.push({ attribute: attrs[i], op: '$sw', value: search });
      }
      options = { op: '$or', criteria: criteria };
    } else {
      // No text (dropdown open): a NON-keyword condition bypasses itemsV2's 3-char keyword rule,
      // so the list pre-loads (up to uriParameters.limit) without forcing the user to type.
      options = { attribute: 'ItemId', op: '$gt', value: 0 };
    }
    return BOTransforms.request.filter(configuration, options);
  };

  // Item On Hand hyperlink: capture the clicked row's item + inv org into page vars so the
  // openOnHand chain can fetch its on-hand breakdown (getPDSCItemOnHand) and open the dialog.
  PageModule.prototype.captureOnHand = function (cell, $page) {
    try {
      var row = ($page.variables.planLinesArray || [])[cell.item.indexes.row];
      if (row) {
        $page.variables.onHandItem = row.item_number || '';
        $page.variables.onHandOrg = row.inv_org_name || '';
        $page.variables.onHandTitle = (row.item_number || '') + (row.inv_org_name ? (' @ ' + row.inv_org_name) : '');
      }
    } catch (e) { /* noop */ }
  };

  // ── CSV Import (symmetric with Export; Excel-compatible) ──────────────────────────────
  // Open a file dialog, read the chosen .csv, and return an array of plan-line row objects
  // keyed by the page's field names. Called from the importPlanLines chain (which POSTs them).
  PageModule.prototype.pickCsvRows = function () {
    var self = this;
    return new Promise(function (resolve) {
      var input = document.createElement('input');
      input.type = 'file';
      input.accept = '.csv,text/csv';
      input.style.display = 'none';
      input.onchange = function () {
        var file = input.files && input.files[0];
        if (!file) { resolve([]); return; }
        var reader = new FileReader();
        reader.onload = function () { try { resolve(self.parseCsv(String(reader.result))); } catch (e) { resolve([]); } };
        reader.onerror = function () { resolve([]); };
        reader.readAsText(file);
      };
      document.body.appendChild(input);
      input.click();
      setTimeout(function () { try { document.body.removeChild(input); } catch (e) { /* noop */ } }, 60000);
    });
  };

  // Split CSV text into rows of cells (RFC-4180-ish: quoted fields, "" escapes, CRLF/LF).
  PageModule.prototype._csvToRows = function (text) {
    var rows = [], row = [], cur = '', i = 0, inQ = false;
    text = String(text).replace(/^﻿/, '');
    while (i < text.length) {
      var ch = text[i];
      if (inQ) {
        if (ch === '"') { if (text[i + 1] === '"') { cur += '"'; i += 2; continue; } inQ = false; i++; continue; }
        cur += ch; i++; continue;
      }
      if (ch === '"') { inQ = true; i++; continue; }
      if (ch === ',') { row.push(cur); cur = ''; i++; continue; }
      if (ch === '\r') { i++; continue; }
      if (ch === '\n') { row.push(cur); rows.push(row); row = []; cur = ''; i++; continue; }
      cur += ch; i++;
    }
    if (cur !== '' || row.length) { row.push(cur); rows.push(row); }
    return rows;
  };

  // Parse CSV text -> [{field:value}]. Header cells map by DG_HEADERS, exact field name, or a
  // small alias table (case/space-insensitive) so an Excel export or hand-typed sheet both work.
  PageModule.prototype.parseCsv = function (text) {
    var rows = this._csvToRows(text);
    if (rows.length < 2) return [];
    var ALIAS = {
      'line_#': 'line_number', 'line_number': 'line_number', 'task_number': 'task_number', 'task_name': 'task_name',
      'item_number': 'item_number', 'item': 'item_number', 'item_description': 'item_desc', 'item_desc': 'item_desc',
      'category': 'item_category', 'item_category': 'item_category', 'tag_number': 'tag_number',
      'critical': 'critical_flag', 'critical_flag': 'critical_flag', 'line_type': 'line_type',
      'planned_qty': 'planned_quantity', 'planned_quantity': 'planned_quantity', 'quantity': 'planned_quantity', 'qty': 'planned_quantity',
      'uom': 'uom', 'planned_cost': 'planned_cost', 'cost': 'planned_cost',
      'currency': 'currency_code', 'currency_code': 'currency_code', 'buyer': 'buyer', 'supplier': 'supplier',
      'destination_type': 'destination_type', 'status': 'status'
    };
    var header = rows[0].map(function (h) {
      var raw = String(h == null ? '' : h).trim();
      var di = DG_HEADERS.indexOf(raw);
      if (di >= 0) return DG_FIELDS[di];
      var n = raw.toLowerCase().replace(/\s+/g, '_');
      return ALIAS[n] || null;
    });
    var out = [];
    for (var r = 1; r < rows.length; r++) {
      var cells = rows[r];
      if (!cells.length || (cells.length === 1 && String(cells[0]).trim() === '')) continue;
      var obj = {};
      for (var c = 0; c < header.length; c++) { if (header[c]) obj[header[c]] = cells[c] != null ? String(cells[c]).trim() : ''; }
      out.push(obj);
    }
    return out;
  };

  return PageModule;
});
