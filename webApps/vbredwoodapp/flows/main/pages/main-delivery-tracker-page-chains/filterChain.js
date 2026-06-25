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
   * Smart-search filter change. On Project Number change: project header (BU + owning Org)
   * from the ORDS project record (getPDSCGetProjectByBU), narrow the BU/Org filters, then load
   * delivery lines from ORDS getPDSCDeliveryTracker (project-scoped). Other filters + keyword
   * refine the loaded rows client-side. Mirrors the Procurement Execution page.
   */
  class FilterChain extends ActionChain {
    async run(context) {
      const { $application, $page } = context;
      const user = $application.variables.user || 'ProcureRite';
      const items = (r) => (r && r.body && Array.isArray(r.body.items)) ? r.body.items : [];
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
          // Project header from ORDS (user-scoped, matches the ORDS project list).
          let header = { projectNumber: pn, businessUnit: '', projectOrg: '' };
          try {
            const hdr = await Actions.callRest(context, { endpoint: 'PDSCBUDetails/getPDSCGetProjectByBU', uriParams: { P_PROJECT_NUMBER: pn, P_USERNAME: user, limit: 500 } });
            const h = items(hdr)[0];
            if (h) {
              header = {
                projectNumber: h.project_number != null ? h.project_number : pn,
                businessUnit: h.bu_name || '',
                projectOrg: h.organization_name || ''
              };
            }
          } catch (e) { /* best-effort */ }
          $page.variables.planHeader = header;
          if (header.businessUnit) $page.variables.businessUnitArray = [{ value: header.businessUnit, label: header.businessUnit }];
          if (header.projectOrg) $page.variables.projectOrgArray = [{ value: header.projectOrg, label: header.projectOrg }];

          // Delivery lines from ORDS (project-scoped; BU-access scoped via P_USERNAME).
          // keyField=null: the view has NO delivery_id column (it was always null), so deduping by
          // it collapsed every row into ONE. Dedup by full-row identity instead so all lines show.
          const rows = await fetchAll(context, 'PDSCBUDetails/getPDSCDeliveryTracker', { P_PROJECT_NUMBER: pn, P_USERNAME: user }, null);
          $page.variables.deliveryAllArray = rows;
          // Auto-pull LIVE Fusion status/dates immediately on project open (user wants live values
          // shown up front; the manual Refresh button re-pulls later). Silent (no toast) since auto.
          $page.variables.deliveryAutoRefresh = true;
          try { await Actions.callChain(context, { chain: 'primaryActionChain' }); } catch (e) { /* best-effort live refresh */ }
        } else {
          $page.variables.planHeader = { projectNumber: '', businessUnit: '', projectOrg: '' };
          $page.variables.deliveryAllArray = [];
        }
        $page.variables.lastProjectNumber = pn;
      }

      // client-side refine of the loaded rows
      let rows = [...($page.variables.deliveryAllArray || [])];
      if (selected.businessUnit != null) rows = rows.filter((r) => matches(r.business_unit, selected.businessUnit));
      if (selected.projectOrg != null) rows = rows.filter((r) => matches(r.project_org, selected.projectOrg));
      if (keyword) {
        const words = String(keyword).toLowerCase().split(/\s+/).filter(Boolean);
        const KW = ['po_number', 'item_number', 'item_description', 'supplier'];
        rows = rows.filter((item) => words.some((w) => KW.some((f) => item[f] && String(item[f]).toLowerCase().includes(w))));
      }
      $page.variables.deliveryArray = rows;
      // Rebuild the read-only data-grid provider (grid binds to deliveryGridData, not the array).
      $page.variables.deliveryGridData = $page.functions.initDeliveryGridData(rows);
    }
  }

  return FilterChain;
});
