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
   * Page enter: load the Project Number smart-search LOV from ORDS (user-scoped, matches the
   * Plan / Execution / Cost Tracker pages): getPDSCProjectDetails. PO Number is a free-text
   * filter, so no LOV is loaded for it.
   */
  class VbEnterChain extends ActionChain {
    async run(context) {
      const { $application, $page } = context;
      $application.variables.activeNavTab = 'main-oracle-po';
      const user = $application.variables.user || 'ProcureRite';

      // Seed an empty data-grid provider so the grid renders its noData message before a project
      // is selected (filterChain rebuilds it once rows load).
      $page.variables.poGridData = $page.functions.initPoGridData([]);

      // Project list: page through ALL projects 500 at a time (fetchAll) — a single capped
      // limit:2000 call hid projects past 2000 (e.g. PAITEST001). PR-096.
      const [proj] = await Promise.allSettled([
        fetchAll(context, 'PDSCBUDetails/getPDSCProjectDetails', { P_USERNAME: user }, 'project_number')
      ]);

      if (proj.status === 'fulfilled' && proj.value) {
        const seenP = Object.create(null);
        $page.variables.projectNumberArray = proj.value
          .map((p) => ({ value: p.project_number, label: p.project_name ? (p.project_number + ' — ' + p.project_name) : p.project_number }))
          .filter((o) => o.value != null && o.value !== '' && !seenP[o.value] && (seenP[o.value] = true));
      }
    }
  }

  return VbEnterChain;
});
