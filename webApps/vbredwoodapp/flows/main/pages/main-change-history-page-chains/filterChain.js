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
   * Smart-search filter change. On Project Number change: set the plan header and load the
   * audit-log rows from ORDS getPDSCPlanDetailsAuditLog (project-scoped, access scoped via
   * P_USERNAME). The keyword refines the loaded rows client-side. lastProjectNumber guards
   * against re-fetching when only the keyword changes. Mirrors the Cost Tracker page.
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
          $page.variables.planHeader = { projectNumber: pn };
          // ORDS op params are p_plan_line_num / p_project_number / P_USERNAME. The earlier
          // P_PROJECT_NUMBER (wrong name) + missing p_plan_line_num returned no rows. Blank
          // line number = all lines for the project.
          const lines = await fetchAll(context, 'PDSCBUDetails/getPDSCPlanDetailsAuditLog', { p_plan_line_num: '', p_project_number: pn, P_USERNAME: user }, null);
          $page.variables.auditLinesAllArray = lines;
        } else {
          $page.variables.planHeader = { projectNumber: '' };
          $page.variables.auditLinesAllArray = [];
        }
        $page.variables.lastProjectNumber = pn;
      }

      // client-side keyword refine of the loaded rows
      let rows = [...($page.variables.auditLinesAllArray || [])];
      if (keyword) {
        const words = String(keyword).toLowerCase().split(/\s+/).filter(Boolean);
        const KW = ['item_number', 'item_desc', 'item_category', 'task_name', 'buyer', 'updated_by', 'modified_value'];
        rows = rows.filter((item) => words.some((w) => KW.some((f) => item[f] && String(item[f]).toLowerCase().includes(w))));
      }
      $page.variables.auditLinesArray = rows;
      // Rebuild the read-only data-grid provider (grid binds to auditGridData, not the array).
      $page.variables.auditGridData = $page.functions.initAuditGridData(rows);
    }
  }

  return FilterChain;
});
