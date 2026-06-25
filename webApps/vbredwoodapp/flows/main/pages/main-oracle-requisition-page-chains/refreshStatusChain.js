/* Copyright (c) 2026, Oracle and/or its affiliates */
define(['vb/action/actionChain', 'vb/action/actions'], (ActionChain, Actions) => {
  'use strict';

  /**
   * Refresh Status — the new-app equivalent of the old PR-View "Sync": re-pull the CURRENT Oracle
   * requisition status from Fusion (purchaseRequisitions.DocumentStatus, reflects approval) for the
   * loaded requisitions and update each row's line_status. Direct REST by requisition number (no OIC
   * sync needed — verified DocumentStatus is live-readable). Re-runs per distinct requisition number.
   */
  class RefreshStatusChain extends ActionChain {
    async run(context) {
      const { $page } = context;
      const silent = $page.variables.reqAutoRefresh === true;
      $page.variables.reqAutoRefresh = false;
      const rows = $page.variables.reqLinesAllArray || [];
      if (!rows.length) {
        if (!silent) await Actions.fireNotificationEvent(context, { summary: 'Refresh Status', message: 'Select a project first.', severity: 'warning', type: 'warning', displayMode: 'transient' });
        return;
      }
      const nums = Array.from(new Set(rows.map((r) => r.requisition_number).filter((n) => n != null && n !== '')));
      const map = Object.create(null);
      await Promise.all(nums.map(async (n) => {
        try {
          const r = await Actions.callRest(context, {
            endpoint: 'FusionFSCM/getRequisitions',
            uriParams: { q: "Requisition='" + String(n).replace(/'/g, "''") + "'", fields: 'Requisition,DocumentStatus', onlyData: true, limit: 1 }
          });
          const it = (r && r.body && Array.isArray(r.body.items)) ? r.body.items : [];
          if (it.length && it[0].DocumentStatus != null) map[String(n)] = it[0].DocumentStatus;
        } catch (e) { /* per-number best-effort */ }
      }));
      const apply = (arr) => (arr || []).map((row) => {
        const s = map[String(row.requisition_number)];
        return (s != null && s !== row.line_status) ? Object.assign({}, row, { line_status: s }) : row;
      });
      $page.variables.reqLinesAllArray = apply($page.variables.reqLinesAllArray);
      $page.variables.reqLinesArray = apply($page.variables.reqLinesArray);
      // Rebuild the data-grid provider so the refreshed statuses show on the grid.
      $page.variables.reqGridData = $page.functions.initReqGridData($page.variables.reqLinesArray);
      if (!silent) await Actions.fireNotificationEvent(context, {
        summary: 'Refresh Status', message: 'Re-pulled live requisition status from Fusion.',
        severity: 'confirmation', type: 'confirmation', displayMode: 'transient'
      });
    }
  }

  return RefreshStatusChain;
});
