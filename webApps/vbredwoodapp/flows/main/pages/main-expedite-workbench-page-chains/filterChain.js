/* Copyright (c) 2026, Oracle and/or its affiliates */
define([
  'vb/action/actionChain',
  'vb/action/actions'
], (ActionChain, Actions) => {
  'use strict';

  async function fetchAll(context, endpoint, uriParams, keyField) {
    const PAGE = 500;
    const all = [];
    const seen = Object.create(null);
    let offset = 0;
    for (let guard = 0; guard < 100; guard++) {
      let body = null;
      try {
        const r = await Actions.callRest(context, { endpoint, uriParams: Object.assign({}, uriParams, { limit: PAGE, offset }) });
        body = r && r.body;
      } catch (e) { break; }
      const items = (body && Array.isArray(body.items)) ? body.items : [];
      let added = 0;
      for (let i = 0; i < items.length; i++) {
        const k = keyField ? String(items[i][keyField]) : JSON.stringify(items[i]);
        if (!seen[k]) { seen[k] = 1; all.push(items[i]); added++; }
      }
      if (items.length === 0 || added === 0 || body.hasMore !== true) break;
      offset += items.length;
    }
    return all;
  }

  // Count the PO activities recorded against one expedite-workbench line (0 on any failure).
  async function activityCount(context, ewid) {
    if (ewid == null) return 0;
    try {
      const r = await Actions.callRest(context, {
        endpoint: 'PDSCBUDetails/getPDSCPOAdditonalDetails',
        uriParams: { p_expedite_workbench_id: ewid, limit: 50 }
      });
      const items = (r && r.body && Array.isArray(r.body.items)) ? r.body.items : [];
      return items.length;
    } catch (e) { return 0; }
  }

  /**
   * Smart-search filter change. On Project Number change: set the plan header, load the
   * expedite lines from ORDS getPDSCExpediteWorkbench (project-scoped, BU-access scoped via
   * P_USERNAME). The Business Unit filter + keyword refine the loaded rows client-side.
   * Mirrors the Cost Tracker / Procurement Execution pages.
   */
  class FilterChain extends ActionChain {
    async run(context) {
      const { $application, $page } = context;
      const user = $application.variables.user || 'ProcureRite';
      const matches = (rowVal, sel) => Array.isArray(sel) ? sel.indexOf(rowVal) !== -1 : rowVal === sel;

      const selected = {};
      let keyword = '';
      const collect = (c) => {
        if (!c) return;
        if (c.text && c.matchBy === 'phrase') { keyword = c.text; return; }
        if (Array.isArray(c.criteria)) { c.criteria.forEach(collect); return; }
        if (c.op === '$eq' || c.op === '$in') {
          if (c.attribute) { selected[c.attribute] = c.value; }
          else if (c.value && typeof c.value === 'object') {
            const k = Object.keys(c.value)[0]; if (k) selected[k] = c.value[k];
          }
        }
      };
      collect($page.variables.filterCriterion);

      const pn = selected.projectNumber || '';

      if (pn !== $page.variables.lastProjectNumber) {
        if (pn) {
          $page.variables.planHeader = { projectNumber: pn, businessUnit: '' };
          const lines = await fetchAll(context, 'PDSCBUDetails/getPDSCExpediteWorkbench', { P_PROJECT_NUMBER: pn, P_USERNAME: user }, null);
          // Tag each line so the grid shows WHICH lines have data to open:
          //  _commHas  — communications present (free, already on the row)
          //  _poActCount — number of PO activities (pre-fetched in parallel, chunked to be kind
          //                to ORDS), so the PO Activities column can badge lines that have any.
          (lines || []).forEach((r) => { r._commHas = !!(r.email_communication || r.communication_notes); r._poActCount = 0; });
          const CHUNK = 10;
          for (let i = 0; i < lines.length; i += CHUNK) {
            const batch = lines.slice(i, i + CHUNK);
            const counts = await Promise.all(batch.map((r) => activityCount(context, r.expedite_workbench_id)));
            batch.forEach((r, j) => { r._poActCount = counts[j]; });
          }
          // Auto-pull LIVE Fusion PO status on project open (the expedite/comms/docs data is
          // app-owned ORDS, but the PO status reflects approval/progress in Fusion — read it live by
          // OrderNumber, quoted finder per PR-086). Best-effort; falls back to the cached status.
          try {
            const nums = Array.from(new Set((lines || []).map((l) => l.purchasing_document_number).filter((n) => n != null && n !== '')));
            const map = Object.create(null);
            await Promise.all(nums.map(async (n) => {
              try {
                const r = await Actions.callRest(context, {
                  endpoint: 'FusionFSCM/getPurchaseOrders',
                  uriParams: { q: "OrderNumber='" + String(n).replace(/'/g, "''") + "'", fields: 'OrderNumber,Status', onlyData: true, limit: 1 }
                });
                const it = (r && r.body && Array.isArray(r.body.items)) ? r.body.items : [];
                if (it.length && it[0].Status != null) map[String(n)] = it[0].Status;
              } catch (e) { /* per-number best-effort */ }
            }));
            (lines || []).forEach((l) => { const s = map[String(l.purchasing_document_number)]; if (s != null) l.line_status = s; });
          } catch (e) { /* live-status best-effort */ }
          $page.variables.expediteLinesAllArray = lines;
        } else {
          $page.variables.planHeader = { projectNumber: '', businessUnit: '' };
          $page.variables.expediteLinesAllArray = [];
        }
        $page.variables.lastProjectNumber = pn;
      }

      // client-side refine of the loaded rows
      let rows = [...($page.variables.expediteLinesAllArray || [])];
      if (selected.businessUnit != null) rows = rows.filter((r) => matches(r.business_unit, selected.businessUnit));
      if (keyword) {
        const words = String(keyword).toLowerCase().split(/\s+/).filter(Boolean);
        const KW = ['item', 'item_desc', 'supplier', 'purchasing_document_number', 'task_name', 'buyer'];
        rows = rows.filter((item) => words.some((w) => KW.some((f) => item[f] && String(item[f]).toLowerCase().includes(w))));
      }
      $page.variables.expediteLinesArray = rows;
    }
  }

  return FilterChain;
});
