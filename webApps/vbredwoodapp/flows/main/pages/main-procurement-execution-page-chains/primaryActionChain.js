/* Copyright (c) 2026, Oracle and/or its affiliates */
define(['vb/action/actionChain', 'vb/action/actions'], (ActionChain, Actions) => {
  'use strict';

  // First item of a Fusion REST GET (or null).
  async function fusionOne(context, endpoint, q, fields) {
    try {
      const r = await Actions.callRest(context, { endpoint, uriParams: { q: q, fields: fields, onlyData: true, limit: 1 } });
      const items = (r && r.body && Array.isArray(r.body.items)) ? r.body.items : [];
      return items.length ? items[0] : null;
    } catch (e) { return null; }
  }

  /**
   * Primary action = Refresh ERP Details — DIRECT Fusion REST (no OIC). For each target line that
   * carries a PO / requisition number, pull its current status straight from Fusion
   * (purchaseOrders.Status / purchaseRequisitions.DocumentStatus) and update the line's status
   * in the grid. Targets = the rows selected in the data-grid, else all loaded lines.
   */
  class PrimaryActionChain extends ActionChain {
    async run(context) {
      const { $page } = context;
      const all = $page.variables.execLinesArray || [];
      const selected = $page.functions.execSelectedRows($page.variables.gridSelection, all);
      const targets = selected.length ? selected : all; // no selection -> refresh all loaded lines

      const withDoc = targets.filter((r) => r.purchase_order || r.purchase_requisition);
      if (!withDoc.length) {
        await this.notify(context, 'Refresh ERP Details',
          targets.length ? 'No requisition/PO numbers on the selected line(s) yet — nothing to refresh.' : 'No execution lines to refresh.',
          'warning');
        return;
      }

      let updated = 0;
      for (let i = 0; i < withDoc.length; i++) {
        const row = withDoc[i];
        let status = null;
        if (row.purchase_order) {
          const po = await fusionOne(context, 'FusionFSCM/getPurchaseOrders', "OrderNumber='" + String(row.purchase_order).replace(/'/g, "''") + "'", 'OrderNumber,Status');
          if (po && po.Status != null) status = po.Status;
        }
        if (status == null && row.purchase_requisition) {
          const req = await fusionOne(context, 'FusionFSCM/getRequisitions', "Requisition='" + String(row.purchase_requisition).replace(/'/g, "''") + "'", 'Requisition,DocumentStatus');
          if (req && req.DocumentStatus != null) status = req.DocumentStatus;
        }
        if (status != null && status !== row.status) {
          // mutate the live row (same object in execLinesAllArray) so the rebuilt grid reflects it
          row.status = status; updated++;
        }
      }

      // Rebuild the grid provider so the refreshed statuses render.
      $page.variables.execLinesArray = ($page.variables.execLinesArray || []).slice();
      $page.variables.execGridData = $page.functions.initExecGridData($page.variables.execLinesArray);

      await this.notify(context, 'Refresh ERP Details',
        'Checked ' + withDoc.length + ' line(s) against Fusion; ' + updated + ' status update(s).',
        'confirmation');
    }

    async notify(context, summary, message, type) {
      await Actions.fireNotificationEvent(context, { summary, message, severity: type, type, displayMode: type === 'error' ? 'persist' : 'transient' });
    }
  }

  return PrimaryActionChain;
});
