/* Copyright (c) 2026, Oracle and/or its affiliates */
define([], function () {
  'use strict';

  var PageModule = function PageModule() {};

  // Export the expedite lines to CSV (client-side Blob download; mirrors the Plan/Execution Export).
  var EXP_FIELDS = ['task_number', 'task_name', 'purchasing_document_number', 'execution_project_name',
    'line_status', 'item', 'item_desc', 'item_category', 'quantity', 'uom', 'supplier', 'buyer', 'expenditure_type'];
  var EXP_HEADERS = ['Task Number', 'Task Name', 'PO Number', 'Execution Project Name',
    'Status', 'Item', 'Item Description', 'Item Category', 'Quantity', 'UOM', 'Supplier', 'Buyer', 'Expenditure Type'];
  PageModule.prototype.exportExpediteCsv = function (rows) {
    rows = rows || [];
    var esc = function (v) { v = (v == null ? '' : String(v)); return '"' + v.replace(/"/g, '""') + '"'; };
    var out = [EXP_HEADERS.map(esc).join(',')];
    rows.forEach(function (r) { out.push(EXP_FIELDS.map(function (f) { return esc(r[f]); }).join(',')); });
    var csv = '﻿' + out.join('\r\n');
    var blob = new Blob([csv], { type: 'text/csv;charset=utf-8;' });
    var url = URL.createObjectURL(blob);
    var a = document.createElement('a');
    a.href = url; a.download = 'expedite-workbench.csv'; a.style.display = 'none';
    document.body.appendChild(a); a.click(); document.body.removeChild(a);
    setTimeout(function () { URL.revokeObjectURL(url); }, 1500);
  };

  // Count distinct non-empty values of a field (KPI band: Distinct POs / Suppliers).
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

  // Count rows whose status is "open" (not closed/received). KPI band: Open.
  PageModule.prototype.openCount = function (arr, field) {
    if (!arr || !arr.length) return 0;
    var n = 0;
    for (var i = 0; i < arr.length; i++) {
      var s = String((arr[i] && arr[i][field]) || '').toLowerCase();
      if (!/closed|received|receive|complete|cancel/.test(s)) n++;
    }
    return n;
  };

  // ── Class-based semantic pill (bound via :class — :style strings don't apply here) ──
  //   green = received/closed/complete/approved; amber = open/in process/pending;
  //   red = cancelled/rejected/hold; grey = default.
  PageModule.prototype.statusClass = function (v) {
    var s = String(v || '').toLowerCase();
    var c = 'pr-pill-grey';
    if (/cancel|reject|hold/.test(s)) c = 'pr-pill-red';
    else if (/receiv|closed|close|complete|approv/.test(s)) c = 'pr-pill-green';
    else if (/open|in process|pending|progress|partial|submit/.test(s)) c = 'pr-pill-amber';
    return 'pr-pill ' + c;
  };

  // Print the current page (invoked from the printPage chain / Print secondary action).
  PageModule.prototype.printPage = function () {
    if (typeof window !== 'undefined' && window.print) { window.print(); }
  };

  // True when a Documents row carries a downloadable payload (data URL in `download`,
  // or an http(s) URL in download/file_url). Drives the Download column template.
  PageModule.prototype.hasDownload = function (row) {
    if (!row) return false;
    var v = row.download || row.file_url || row.url;
    return !!(v && typeof v === 'string' && v.length);
  };

  // Trigger a browser download for a Documents row. Handles base64 data URLs
  // (download field = "data:<mime>;base64,..." as the old app stored) and plain
  // http(s) URLs (opened in a new tab). Best-effort, no-op if nothing usable.
  PageModule.prototype.downloadDoc = function (row) {
    if (!row) return;
    var v = row.download || row.file_url || row.url;
    if (!v || typeof v !== 'string') return;
    var name = row.document_name || 'document';
    try {
      if (/^https?:\/\//i.test(v)) {
        window.open(v, '_blank');
        return;
      }
      var href = v;
      if (v.indexOf('data:') !== 0) {
        // Raw base64 without a data-URL prefix: wrap it generically.
        href = 'data:application/octet-stream;base64,' + v;
      }
      var link = document.createElement('a');
      link.href = href;
      link.download = name;
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
    } catch (e) { /* noop */ }
  };

  return PageModule;
});
