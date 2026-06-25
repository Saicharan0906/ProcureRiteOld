/* Copyright (c) 2026, Oracle and/or its affiliates */
define([
  'vb/action/actionChain',
  'vb/action/actions'
], (ActionChain, Actions) => {
  'use strict';

  /**
   * Fetch ALL rows from an ORDS GET, paging past the default 25-row page cap.
   */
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

  /** Single REST page fetch -> items[] (empty on error). */
  async function restItems(context, endpoint, uriParams) {
    try {
      const r = await Actions.callRest(context, { endpoint, uriParams: Object.assign({ onlyData: true }, uriParams || {}) });
      const b = r && r.body;
      return (b && Array.isArray(b.items)) ? b.items : [];
    } catch (e) { return []; }
  }

  /**
   * Page enter: highlight the nav tab and load the smart-search filter LOVs.
   *
   * Filter LOVs are REST-first with an ORDS fallback (template for the other pages):
   *   - Project Number  : FusionFSCM/getProjects  -> ORDS getPDSCProjectDetails (user-scoped)
   *   - Business Unit    : dev20/getPrjBusinessUnitsLOV -> ORDS getPDSCBUDetails
   *   - Item Category    : FusionFSCM/getItemCategories (capped) -> ORDS getPDSCItemCategories
   * Each LOV is wrapped independently so one failure never blanks the others. Output array
   * shapes ({ value, label }) are unchanged — only the source of each LOV moves.
   */
  class VbEnterChain extends ActionChain {
    async run(context) {
      const { $application, $page, $functions } = context;
      $application.variables.activeNavTab = 'main-project-procurement-plan';
      const user = $application.variables.user || 'ProcureRite';

      // Seed the Manage Columns model from the full column list (all visible initially).
      if (!($page.variables.activeColumns || []).length) {
        $page.variables.activeColumns = $functions.colMeta($page.variables.allColumns);
        $page.variables.hiddenColumns = [];
      }

      const opts = (arr, field) => {
        const seen = Object.create(null);
        return arr.map((o) => ({ value: o[field], label: o[field] }))
          .filter((o) => o.value != null && o.value !== '' && !seen[o.value] && (seen[o.value] = true));
      };
      // Dedup'd { value, label } from an arbitrary value/label accessor.
      const optsMap = (arr, valFn, labFn) => {
        const seen = Object.create(null);
        const out = [];
        for (let i = 0; i < arr.length; i++) {
          const v = valFn(arr[i]);
          if (v == null || v === '' || seen[v]) continue;
          seen[v] = true;
          out.push({ value: v, label: labFn(arr[i]) });
        }
        return out;
      };

      // --- Project Number: Fusion getProjects (REST only, first 500) ---
      const projTask = (async () => {
        const f = await restItems(context, 'FusionFSCM/getProjects', {
          fields: 'ProjectNumber,ProjectName,ProjectId', limit: 500
        });
        return optsMap(f,
          (p) => p.ProjectNumber,
          (p) => p.ProjectName ? (p.ProjectNumber + ' — ' + p.ProjectName) : p.ProjectNumber);
      })();

      // --- Business Unit: Fusion dev20/getPrjBusinessUnitsLOV (REST only, first 500) ---
      const buTask = (async () => {
        const f = await restItems(context, 'dev20/getPrjBusinessUnitsLOV', { fields: 'BusinessUnitName,BusinessUnitId', limit: 500 });
        return optsMap(f, (b) => b.BusinessUnitName, (b) => b.BusinessUnitName);
      })();

      // --- Item Category: Fusion getItemCategories, PURCHASING catalog only (REST only, first 500) ---
      // Unfiltered, itemCategories returns every catalog (GST/UNSPSC/etc.) — useless for a PR.
      // Restrict to the Purchasing catalog and use the CategoryName for value+label, because
      // requisition/PO creation sends CategoryName (createRequisition: CategoryName = item_category).
      const catTask = (async () => {
        const f = await restItems(context, 'FusionFSCM/getItemCategories', { q: "CatalogCode='Purchasing'", fields: 'CategoryCode,CategoryName', limit: 500 });
        return optsMap(f, (c) => c.CategoryName, (c) => c.CategoryName);
      })();

      const [proj, bu, cat] = await Promise.allSettled([projTask, buTask, catTask]);

      if (proj.status === 'fulfilled' && proj.value) $page.variables.projectNumberArray = proj.value;
      if (bu.status === 'fulfilled' && bu.value) $page.variables.businessUnitArray = bu.value;
      if (cat.status === 'fulfilled' && cat.value) $page.variables.itemCategoryArray = cat.value;

      // Build the editable data-grid provider stack (BufferingDataProvider + RowDataGridProvider)
      // over the (initially empty) planLinesADP. Rebuilt by filterChain after lines load.
      try { await Actions.callChain(context, { chain: 'initPlanGrid' }); } catch (e) { /* grid best-effort */ }
    }
  }

  return VbEnterChain;
});
