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
   * material receipt lines from ORDS getPDSCGetItemsMaterialAlloc (project-scoped). The
   * Business Unit filter + keyword refine the loaded rows client-side. Mirrors the Cost
   * Tracker / Procurement Execution page.
   */
  class FilterChain extends ActionChain {
    async run(context) {
      const { $page } = context;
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
          // Full material-allocation rows (po_number, status, supplier, task, quantities, …) come
          // from getPDSCMaterialAlloc. getPDSCGetItemsMaterialAlloc only returns item_number, which
          // left every other column blank. Blank item/PO loads the whole project (mirrors old app).
          const lines = await fetchAll(context, 'PDSCBUDetails/getPDSCMaterialAlloc', { p_item_number: '', p_project_number: pn, p_po_number: '' }, null);
          // Stable per-row key for grid selection (mirrors the original app's addUniqId).
          (lines || []).forEach((r, i) => { r.uid = i + 1; });
          $page.variables.receiptLinesAllArray = lines;
        } else {
          $page.variables.planHeader = { projectNumber: '', businessUnit: '' };
          $page.variables.receiptLinesAllArray = [];
        }
        $page.variables.lastProjectNumber = pn;
      }

      // client-side refine of the loaded rows
      let rows = [...($page.variables.receiptLinesAllArray || [])];
      if (selected.businessUnit != null) rows = rows.filter((r) => matches(r.business_unit, selected.businessUnit));
      if (keyword) {
        const words = String(keyword).toLowerCase().split(/\s+/).filter(Boolean);
        const KW = ['item_number', 'item_description', 'supplier', 'po_number', 'plan_task_name', 'plan_buyer', 'receipt_number'];
        rows = rows.filter((item) => words.some((w) => KW.some((f) => item[f] && String(item[f]).toLowerCase().includes(w))));
      }
      $page.variables.receiptLinesArray = rows;
    }
  }

  return FilterChain;
});
