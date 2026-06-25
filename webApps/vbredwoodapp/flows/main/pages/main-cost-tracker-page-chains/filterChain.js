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

  /**
   * Smart-search filter change. On Project Number change: set the plan header, load the
   * cost tracker lines from ORDS getPDSCCostTracker (project-scoped, BU-access scoped via
   * P_USERNAME). The Business Unit filter + keyword refine the loaded rows client-side.
   * Mirrors the Procurement Execution page.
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
          const lines = await fetchAll(context, 'PDSCBUDetails/getPDSCCostTracker', { P_PROJECT_NUMBER: pn, P_USERNAME: user }, null);
          $page.variables.costLinesAllArray = lines;
          // Auto-pull LIVE Fusion status/tax/received-billed on project open; manual Refresh re-pulls later.
          $page.variables.costAutoRefresh = true;
          try { await Actions.callChain(context, { chain: 'refreshFusionChain' }); } catch (e) { /* best-effort */ }
        } else {
          $page.variables.planHeader = { projectNumber: '', businessUnit: '' };
          $page.variables.costLinesAllArray = [];
        }
        $page.variables.lastProjectNumber = pn;
      }

      // client-side refine of the loaded rows
      let rows = [...($page.variables.costLinesAllArray || [])];
      if (selected.businessUnit != null) rows = rows.filter((r) => matches(r.business_unit, selected.businessUnit));
      if (keyword) {
        const words = String(keyword).toLowerCase().split(/\s+/).filter(Boolean);
        const KW = ['item_number', 'item_description', 'supplier', 'po_number', 'plan_task_name', 'plan_buyer'];
        rows = rows.filter((item) => words.some((w) => KW.some((f) => item[f] && String(item[f]).toLowerCase().includes(w))));
      }
      $page.variables.costLinesArray = rows;
      // Rebuild the read-only data-grid provider (grid binds to costGridData, not the array).
      $page.variables.costGridData = $page.functions.initCostGridData(rows);
    }
  }

  return FilterChain;
});
