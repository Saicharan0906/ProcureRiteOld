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
   * Page enter: load the smart-search filter LOVs from ORDS (user-scoped, matches the
   * Plan / Execution pages): Project Number (getPDSCProjectDetails) and Business Unit
   * (getPDSCBUDetails).
   */
  class VbEnterChain extends ActionChain {
    async run(context) {
      const { $application, $page } = context;
      $application.variables.activeNavTab = 'main-cost-tracker';
      const user = $application.variables.user || 'ProcureRite';

      // Seed an empty data-grid provider so the grid renders its noData message before a project
      // is selected (filterChain rebuilds it once rows load).
      $page.variables.costGridData = $page.functions.initCostGridData([]);

      const opts = (arr, field) => {
        const seen = Object.create(null);
        return arr.map((o) => ({ value: o[field], label: o[field] }))
          .filter((o) => o.value != null && o.value !== '' && !seen[o.value] && (seen[o.value] = true));
      };

      // Project list: page through ALL of them 500 at a time (fetchAll, same as Business Unit) —
      // the single limit:2000 call CAPPED the list, so projects past 2000 (e.g. PAITEST001) were
      // missing from the dropdown. The smart-search filter then searches the FULL loaded set
      // client-side. ~6,500 projects -> a few page round-trips on open, then instant typing.
      const [proj, bu] = await Promise.allSettled([
        fetchAll(context, 'PDSCBUDetails/getPDSCProjectDetails', { P_USERNAME: user }, 'project_number'),
        fetchAll(context, 'PDSCBUDetails/getPDSCBUDetails', {}, 'bu_name')
      ]);

      if (proj.status === 'fulfilled' && proj.value) {
        const seenP = Object.create(null);
        $page.variables.projectNumberArray = proj.value
          .map((p) => ({ value: p.project_number, label: p.project_name ? (p.project_number + ' — ' + p.project_name) : p.project_number }))
          .filter((o) => o.value != null && o.value !== '' && !seenP[o.value] && (seenP[o.value] = true));
      }
      if (bu.status === 'fulfilled' && bu.value) $page.variables.businessUnitArray = opts(bu.value, 'bu_name');
    }
  }

  return VbEnterChain;
});
