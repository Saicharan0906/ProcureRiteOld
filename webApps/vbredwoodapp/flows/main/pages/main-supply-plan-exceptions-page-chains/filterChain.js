/* Copyright (c) 2026, Oracle and/or its affiliates */
define([
  'vb/action/actionChain',
  'vb/action/actions'
], (ActionChain, Actions) => {
  'use strict';

  /**
   * Best-effort load of supply plan exceptions. The old app used a
   * businessObjects/getall_SupplyExceptions service that does NOT exist in this app,
   * so the call is wrapped in try/catch; on failure (or empty body) returns []. No
   * service is invented.
   */
  async function loadExceptions(context) {
    try {
      const r = await Actions.callRest(context, { endpoint: 'businessObjects/getall_SupplyExceptions' });
      const body = r && r.body;
      if (body && Array.isArray(body.items)) return body.items;
      if (Array.isArray(body)) return body;
    } catch (e) { /* service not available in this app — fall through to empty */ }
    return [];
  }

  /**
   * Smart-search change. Keyword only (view-only page, no filters). Ensures the full set
   * is loaded best-effort, then refines client-side by keyword across the visible columns.
   */
  class FilterChain extends ActionChain {
    async run(context) {
      const { $page } = context;

      if (!$page.variables.exceptionsAllArray || !$page.variables.exceptionsAllArray.length) {
        $page.variables.exceptionsAllArray = await loadExceptions(context);
      }

      let keyword = '';
      const collect = (c) => {
        if (!c) return;
        if (c.text && c.matchBy === 'phrase') { keyword = c.text; return; }
        if (Array.isArray(c.criteria)) { c.criteria.forEach(collect); return; }
      };
      collect($page.variables.filterCriterion);

      let rows = [...($page.variables.exceptionsAllArray || [])];
      if (keyword) {
        const words = String(keyword).toLowerCase().split(/\s+/).filter(Boolean);
        const KW = ['item', 'warehouse', 'project', 'task1'];
        rows = rows.filter((item) => words.some((w) => KW.some((f) => item[f] && String(item[f]).toLowerCase().includes(w))));
      }
      $page.variables.exceptionsArray = rows;
    }
  }

  return FilterChain;
});
