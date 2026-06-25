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
   * Smart-search filter change. Requisition lines are scoped by Project Number AND Requisition
   * Number. ProjectNumberFilter is a SelectSingle LOV; RequisitionNumberFilter is free text.
   * When the project (or requisition number) changes, reload the read-only requisition lines
   * from ORDS getPDSCPRViewOnlyForm (BU-access scoped via P_USERNAME). The keyword refines the
   * loaded rows client-side. Mirrors the Cost Tracker page.
   */
  class FilterChain extends ActionChain {
    async run(context) {
      const { $application, $page } = context;
      const user = $application.variables.user || 'ProcureRite';

      const selected = {};
      let keyword = '';
      const collect = (c) => {
        if (!c) return;
        if (c.text && c.matchBy === 'phrase') { keyword = c.text; return; }
        if (Array.isArray(c.criteria)) { c.criteria.forEach(collect); return; }
        // SelectSingle (projectNumber) arrives as $eq/$in; TextFilter (requisitionNumber)
        // arrives as a text op ($co/$sw/$eq) carrying the typed value.
        if (c.op === '$eq' || c.op === '$in' || c.op === '$co' || c.op === '$sw' || c.op === '$ew') {
          if (c.attribute) { selected[c.attribute] = (c.value && typeof c.value === 'object') ? c.value[c.attribute] : c.value; }
          else if (c.value && typeof c.value === 'object') {
            const k = Object.keys(c.value)[0]; if (k) selected[k] = c.value[k];
          } else if (c.field) { selected[c.field] = c.value; }
        }
      };
      collect($page.variables.filterCriterion);

      const pn = selected.projectNumber || '';
      const reqRaw = selected.requisitionNumber;
      const reqNum = (reqRaw == null) ? '' : String(Array.isArray(reqRaw) ? reqRaw[0] : reqRaw).trim();

      // Load the full set of requisition lines for the project ONCE (blank requisition number).
      // Every row carries its own requisition_number, so the requisition-number filter is applied
      // client-side below — no per-number server round-trip, so partial matches work too.
      if (pn !== $page.variables.lastProjectNumber) {
        if (pn) {
          $page.variables.planHeader = { projectNumber: pn };
          let lines = await fetchAll(context, 'PDSCBUDetails/getPDSCPRViewOnlyForm',
            { p_project_number: pn, p_req_number: '', P_USERNAME: user }, null);
          // Fallback: if the project-scoped (blank requisition) call returns nothing but a
          // requisition number is typed, fetch by that requisition number directly.
          if ((!lines || lines.length === 0) && reqNum) {
            lines = await fetchAll(context, 'PDSCBUDetails/getPDSCPRViewOnlyForm',
              { p_project_number: pn, p_req_number: reqNum, P_USERNAME: user }, null);
          }
          $page.variables.reqLinesAllArray = lines;
          // Auto-pull LIVE Fusion requisition status on project open; manual Refresh re-pulls later.
          $page.variables.reqAutoRefresh = true;
          try { await Actions.callChain(context, { chain: 'refreshStatusChain' }); } catch (e) { /* best-effort */ }
        } else {
          $page.variables.planHeader = { projectNumber: '' };
          $page.variables.reqLinesAllArray = [];
        }
        $page.variables.lastProjectNumber = pn;
      }

      // client-side refine of the loaded rows. The requisition-number filter (and keyword)
      // match against the requisition_number carried on every loaded row, so typing a
      // requisition number in either the dedicated filter or the main search box narrows
      // the grid instantly without a server round-trip.
      let rows = [...($page.variables.reqLinesAllArray || [])];
      if (reqNum) {
        const q = reqNum.toLowerCase();
        rows = rows.filter((r) => r.requisition_number != null && String(r.requisition_number).toLowerCase().includes(q));
      }
      if (keyword) {
        const words = String(keyword).toLowerCase().split(/\s+/).filter(Boolean);
        const KW = ['requisition_number', 'item_number', 'item_description', 'category_name', 'line_number', 'created_by', 'supplier_duns'];
        rows = rows.filter((item) => words.some((w) => KW.some((f) => item[f] && String(item[f]).toLowerCase().includes(w))));
      }
      $page.variables.reqLinesArray = rows;
      // Rebuild the read-only data-grid provider (grid binds to reqGridData, not the array).
      $page.variables.reqGridData = $page.functions.initReqGridData(rows);
    }
  }

  return FilterChain;
});
