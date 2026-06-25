/* Copyright (c) 2026, Oracle and/or its affiliates */
define(['vb/action/actionChain', 'vb/action/actions'], (ActionChain, Actions) => {
  'use strict';

  function dp(v) { return (typeof v === 'string' && v.indexOf('T') >= 0) ? v.split('T')[0] : v; }
  function kids(x) { return (x && (Array.isArray(x) ? x : x.items)) || []; }

  /**
   * Refresh = re-pull the CURRENT Fusion state for every PO in view and update the live columns
   * in-memory (status + the schedule dates), then rebuild the grid. The grid otherwise reads the
   * RITE_PDSC_ORACLE_PO_DETAILS cache, which is only written at PO-create time and goes stale as the
   * PO is approved / progresses — so without this the Status etc. never change. Same live-by-number
   * approach as the Oracle PO "Refresh Status" (PR-086: the Fusion string finder value MUST be quoted).
   */
  class PrimaryActionChain extends ActionChain {
    async run(context) {
      const { $page } = context;
      // Silent when auto-invoked from filterChain on project open; toast only on manual Refresh.
      const silent = $page.variables.deliveryAutoRefresh === true;
      $page.variables.deliveryAutoRefresh = false;
      const rows = $page.variables.deliveryAllArray || [];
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
        const lines = kids(po.lines);
        const ln = lines.find((x) => String(x.Item) === String(row.item_number)) || lines[0] || {};
        const sch = kids(ln.schedules);
        const s = sch[0] || {};
        return Object.assign({}, row, {
          line_status: po.Status, document_status: po.Status,
          approved_date: dp(po.OrderDate), revised_date: dp(po.LastUpdateDate),
          need_by_date: dp(s.RequestedDeliveryDate), promised_date: dp(s.PromisedDeliveryDate),
          requested_ship_date: dp(s.RequestedShipDate), promised_ship_date: dp(s.PromisedShipDate)
        });
      });
      $page.variables.deliveryAllArray = apply($page.variables.deliveryAllArray);
      $page.variables.deliveryArray = apply($page.variables.deliveryArray);
      $page.variables.deliveryGridData = $page.functions.initDeliveryGridData($page.variables.deliveryArray);

      if (!silent) await Actions.fireNotificationEvent(context, {
        summary: 'Refresh', message: 'Re-pulled live PO status + dates from Fusion for ' + nums.length + ' PO(s).',
        severity: 'confirmation', type: 'confirmation', displayMode: 'transient'
      });
    }
  }

  return PrimaryActionChain;
});
