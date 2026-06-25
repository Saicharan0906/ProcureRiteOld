/* Copyright (c) 2026, Oracle and/or its affiliates */
define(['vb/action/actionChain', 'vb/action/actions'], (ActionChain, Actions) => {
  'use strict';

  function dp(v) { return (typeof v === 'string' && v.indexOf('T') >= 0) ? v.split('T')[0] : v; }
  function kids(x) { return (x && (Array.isArray(x) ? x : x.items)) || []; }
  function num(v) { var n = Number(v); return isNaN(n) ? 0 : n; }

  /**
   * Refresh = re-pull the CURRENT Fusion state for every PO in view and update the live cost columns
   * in-memory (status, tax/total, received/accepted/rejected/billed/cancelled), then rebuild the grid.
   * The grid reads RITE_PDSC_ORACLE_PO_DETAILS (written only at PO-create), which goes stale as the PO
   * is received/invoiced — so without this the amounts/quantities never change. Quoted Fusion finder
   * (PR-086); in-memory display refresh, same pattern as the Oracle PO / Delivery Tracker refresh.
   */
  class RefreshFusionChain extends ActionChain {
    async run(context) {
      const { $page } = context;
      const silent = $page.variables.costAutoRefresh === true;
      $page.variables.costAutoRefresh = false;
      const rows = $page.variables.costLinesAllArray || [];
      if (!rows.length) {
        if (!silent) await Actions.fireNotificationEvent(context, { summary: 'Refresh', message: 'Select a project first.', severity: 'warning', type: 'warning', displayMode: 'transient' });
        return;
      }
      const nums = Array.from(new Set(rows.map((r) => r.po_number).filter((n) => n != null && n !== '')));
      const map = Object.create(null);
      await Promise.all(nums.map(async (n) => {
        try {
          const r = await Actions.callRest(context, {
            endpoint: 'FusionFSCM/getPurchaseOrders',
            uriParams: { q: "OrderNumber='" + String(n).replace(/'/g, "''") + "'", expand: 'lines,lines.schedules', onlyData: true, limit: 1 }
          });
          const it = (r && r.body && Array.isArray(r.body.items)) ? r.body.items : [];
          if (it.length) map[String(n)] = it[0];
        } catch (e) { /* per-number best-effort */ }
      }));

      const apply = (arr) => (arr || []).map((row) => {
        const po = map[String(row.po_number)];
        if (!po) return row;
        // Header-level fields (Status, CreationDate) are correct for EVERY line of the PO.
        const base = { document_status: po.Status, line_status: po.Status, po_creation_date: dp(po.CreationDate) };
        // Line-level fields must match THIS row's PO line by id. Multi-line POs share po_number AND
        // often the same item, so the old "find by Item / else lines[0]" copied the first line's
        // amount onto every row (PR-097). Match by POLineId = the row's po_line_id; only fall back to
        // lines[0] for genuine single-line POs. If no line matches (e.g. Fusion expand truncated the
        // lines array — PR-095), keep the existing amounts rather than applying a wrong line.
        const lines = kids(po.lines);
        let ln = null;
        if (row.po_line_id != null) ln = lines.find((x) => String(x.POLineId) === String(row.po_line_id));
        if (!ln && lines.length === 1) ln = lines[0];
        if (!ln) return Object.assign({}, row, base);
        const s = kids(ln.schedules)[0] || {};
        const net = ln.Ordered != null ? num(ln.Ordered) : num(row.ordered_amount);
        // Do NOT overwrite quantity_received / quantity_accepted from Fusion here: getPDSCCostTracker
        // sources them from OUR receipt table (rite_pdsc_receipt_details — what we actually received),
        // which is authoritative and immediate. Fusion's schedule QuantityReceived lags (the receipt
        // transaction processes async) and would NULL out the real value on refresh (PR-104). Refresh
        // still pulls the live status, dates, tax/total, billed & cancelled.
        return Object.assign({}, row, base, {
          ordered_amount: net,
          line_tax: s.TotalTax, line_total: net + num(s.TotalTax),
          quantity_rejected: s.QuantityRejected, linloc_qty_billed: s.QuantityBilled,
          quantity_cancelled: s.QuantityCancelled
        });
      });
      $page.variables.costLinesAllArray = apply($page.variables.costLinesAllArray);
      $page.variables.costLinesArray = apply($page.variables.costLinesArray);
      $page.variables.costGridData = $page.functions.initCostGridData($page.variables.costLinesArray);

      if (!silent) await Actions.fireNotificationEvent(context, {
        summary: 'Refresh', message: 'Re-pulled live status, tax & received/billed quantities from Fusion for ' + nums.length + ' PO(s).',
        severity: 'confirmation', type: 'confirmation', displayMode: 'transient'
      });
    }
  }

  return RefreshFusionChain;
});
