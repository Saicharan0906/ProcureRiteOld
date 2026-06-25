/* Copyright (c) 2026, Oracle and/or its affiliates */
define(['vb/action/actionChain', 'vb/action/actions'], (ActionChain, Actions) => {
  'use strict';

  function dp(v) { return (typeof v === 'string' && v.indexOf('T') >= 0) ? v.split('T')[0] : v; }
  function kids(x) { return (x && (Array.isArray(x) ? x : x.items)) || []; }
  function num(v) { var n = Number(v); return isNaN(n) ? 0 : n; }

  /**
   * Refresh Status — new-app equivalent of the old PO-View "Sync": re-pull the CURRENT Fusion PO
   * state for the loaded POs and update the LIVE columns in-memory (status reflects approval; dates,
   * received/accepted/rejected/billed/cancelled reflect receiving + invoicing; tax/total recompute).
   * The grid otherwise reads RITE_PDSC_ORACLE_PO_DETAILS, written only at PO-create time, so it goes
   * stale. Direct REST by OrderNumber — PR-086: the Fusion string finder value MUST be quoted.
   */
  class RefreshStatusChain extends ActionChain {
    async run(context) {
      const { $page } = context;
      const silent = $page.variables.poAutoRefresh === true;
      $page.variables.poAutoRefresh = false;
      const rows = $page.variables.poLinesAllArray || [];
      if (!rows.length) {
        if (!silent) await Actions.fireNotificationEvent(context, { summary: 'Refresh Status', message: 'Select a project first.', severity: 'warning', type: 'warning', displayMode: 'transient' });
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
        const lines = kids(po.lines);
        const ln = lines.find((x) => String(x.Item) === String(row.item_number)) || lines[0] || {};
        const s = kids(ln.schedules)[0] || {};
        const tax = ln.Ordered != null ? num(ln.Ordered) : num(row.ordered_amount);
        const taxv = num(s.TotalTax);
        return Object.assign({}, row, {
          line_status: po.Status, document_status: po.Status,
          approved_date: dp(po.OrderDate), revised_date: dp(po.LastUpdateDate),
          need_by_date: dp(s.RequestedDeliveryDate), promised_date: dp(s.PromisedDeliveryDate),
          requested_ship_date: dp(s.RequestedShipDate), promised_ship_date: dp(s.PromisedShipDate),
          quantity_received: s.QuantityReceived, quantity_accepted: s.QuantityAccepted,
          quantity_rejected: s.QuantityRejected, linloc_qty_billed: s.QuantityBilled,
          quantity_cancelled: s.QuantityCancelled,
          line_tax: s.TotalTax, line_total: tax + taxv
        });
      });
      $page.variables.poLinesAllArray = apply($page.variables.poLinesAllArray);
      $page.variables.poLinesArray = apply($page.variables.poLinesArray);
      // Rebuild the data-grid provider so the refreshed values show on the grid.
      $page.variables.poGridData = $page.functions.initPoGridData($page.variables.poLinesArray);
      if (!silent) await Actions.fireNotificationEvent(context, {
        summary: 'Refresh Status', message: 'Re-pulled live status, dates & received/billed quantities from Fusion.',
        severity: 'confirmation', type: 'confirmation', displayMode: 'transient'
      });
    }
  }

  return RefreshStatusChain;
});
