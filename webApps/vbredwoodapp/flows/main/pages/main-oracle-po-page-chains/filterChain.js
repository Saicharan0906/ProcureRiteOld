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
   * Smart-search filter change. Two filters: Project Number (SelectSingle LOV) and PO Number
   * (free-text TextFilter on field poNumber). When a project is selected, load read-only Fusion
   * PO lines from ORDS getPDSCPOViewOnlyForm scoped by Project Number AND PO Number (BU-access
   * scoped via P_USERNAME). The PO Number text + keyword further refine the loaded rows
   * client-side. Mirrors the Cost Tracker page.
   */
  class FilterChain extends ActionChain {
    async run(context) {
      const { $application, $page } = context;
      const user = $application.variables.user || 'ProcureRite';

      const selected = {};
      let keyword = '';
      const collect = (c) => {
        if (!c) return;
        // free-text keyword (phrase match) → keyword search box
        if (c.text && c.matchBy === 'phrase' && !c.attribute) { keyword = c.text; return; }
        if (Array.isArray(c.criteria)) { c.criteria.forEach(collect); return; }
        // SelectSingle ($eq / $in) and TextFilter (text op such as $co/$sw/$eq) both expose attribute
        if (c.attribute && (c.value != null || c.text != null)) {
          selected[c.attribute] = (c.value != null) ? c.value : c.text;
          return;
        }
        if ((c.op === '$eq' || c.op === '$in') && c.value && typeof c.value === 'object') {
          const k = Object.keys(c.value)[0]; if (k) selected[k] = c.value[k];
        }
      };
      collect($page.variables.filterCriterion);

      const pn = selected.projectNumber || '';
      const poNum = (selected.poNumber != null) ? String(selected.poNumber).trim() : '';

      // Load the full set of PO lines for the project ONCE (blank PO number). Every row carries
      // its own po_number, so the PO-number filter is applied client-side below — no per-number
      // server round-trip, which means partial matches work and there is no empty-dropdown reload.
      if (pn !== $page.variables.lastProjectNumber) {
        if (pn) {
          $page.variables.planHeader = { projectNumber: pn };
          let lines = await fetchAll(
            context,
            'PDSCBUDetails/getPDSCPOViewOnlyForm',
            { p_project_number: pn, p_po_number: '', P_USERNAME: user },
            null
          );
          // Fallback: if the project-scoped (blank PO) call returns nothing but a PO number is
          // typed, fetch by that PO number directly so the grid is never empty when it shouldn't be.
          if ((!lines || lines.length === 0) && poNum) {
            lines = await fetchAll(
              context,
              'PDSCBUDetails/getPDSCPOViewOnlyForm',
              { p_project_number: pn, p_po_number: poNum, P_USERNAME: user },
              null
            );
          }
          $page.variables.poLinesAllArray = lines;
          // Auto-pull LIVE Fusion status/dates/qtys on project open; manual Refresh re-pulls later.
          $page.variables.poAutoRefresh = true;
          try { await Actions.callChain(context, { chain: 'refreshStatusChain' }); } catch (e) { /* best-effort */ }
        } else {
          $page.variables.planHeader = { projectNumber: '' };
          $page.variables.poLinesAllArray = [];
        }
        $page.variables.lastProjectNumber = pn;
      }

      // client-side refine of the loaded rows
      let rows = [...($page.variables.poLinesAllArray || [])];
      if (poNum) {
        const p = poNum.toLowerCase();
        rows = rows.filter((r) => r.po_number != null && String(r.po_number).toLowerCase().includes(p));
      }
      if (keyword) {
        const words = String(keyword).toLowerCase().split(/\s+/).filter(Boolean);
        const KW = ['po_number', 'item_number', 'item_description', 'atp_requisition_number', 'purchasing_category'];
        rows = rows.filter((item) => words.some((w) => KW.some((f) => item[f] && String(item[f]).toLowerCase().includes(w))));
      }
      $page.variables.poLinesArray = rows;
      // Rebuild the read-only data-grid provider (grid binds to poGridData, not the array).
      $page.variables.poGridData = $page.functions.initPoGridData(rows);
    }
  }

  return FilterChain;
});
