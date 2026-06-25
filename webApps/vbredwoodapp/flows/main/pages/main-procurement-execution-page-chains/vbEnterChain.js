/* Copyright (c) 2026, Oracle and/or its affiliates */
define([
  'vb/action/actionChain',
  'vb/action/actions'
], (ActionChain, Actions) => {
  'use strict';

  /** Single REST page fetch -> items[] (empty on error). */
  async function restItems(context, endpoint, uriParams) {
    try {
      const r = await Actions.callRest(context, { endpoint, uriParams: Object.assign({ onlyData: true }, uriParams || {}) });
      const b = r && r.body;
      return (b && Array.isArray(b.items)) ? b.items : [];
    } catch (e) { return []; }
  }

  /**
   * Page enter: load the smart-search filter LOVs via direct Fusion REST ONLY (no ORDS
   * fallback), first 500 rows — mirrors the Plan page so the two screens match:
   *   Project Number (FusionFSCM/getProjects), Business Unit (dev20/getPrjBusinessUnitsLOV),
   *   Item Category (FusionFSCM/getItemCategories, PURCHASING catalog, by name).
   */
  class VbEnterChain extends ActionChain {
    async run(context) {
      const { $application, $page } = context;
      $application.variables.activeNavTab = 'main-procurement-execution';

      // Dedup'd { value, label } from value/label accessors.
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

      const projTask = (async () => {
        const f = await restItems(context, 'FusionFSCM/getProjects', { fields: 'ProjectNumber,ProjectName,ProjectId', limit: 500 });
        return optsMap(f, (p) => p.ProjectNumber, (p) => p.ProjectName ? (p.ProjectNumber + ' — ' + p.ProjectName) : p.ProjectNumber);
      })();
      const buTask = (async () => {
        const f = await restItems(context, 'dev20/getPrjBusinessUnitsLOV', { fields: 'BusinessUnitName,BusinessUnitId', limit: 500 });
        return optsMap(f, (b) => b.BusinessUnitName, (b) => b.BusinessUnitName);
      })();
      const catTask = (async () => {
        const f = await restItems(context, 'FusionFSCM/getItemCategories', { q: "CatalogCode='Purchasing'", fields: 'CategoryCode,CategoryName', limit: 500 });
        return optsMap(f, (c) => c.CategoryName, (c) => c.CategoryName);
      })();
      // Negotiation Type / Style / Template now come from DIRECT Fusion REST (one call to
      // supplierNegotiationTemplates) instead of the ORDS RITE_PDSC_NEGOTIATION_TEMPLATES cache.
      // Fetch once on page enter, keep the raw rows (negTemplatesAll) for the cascade + the create
      // (it carries NegotiationTypeId / POStyleId / AuctionHeaderId), and derive distinct Type/Style.
      const negTplTask = restItems(context, 'FusionFSCM/getSupplierNegotiationTemplates',
        { fields: 'NegotiationType,NegotiationTypeId,NegotiationStyle,NegotiationTemplate,POStyleId,AuctionHeaderId,ProcurementBU,GlobalTemplateFlag', limit: 500 });

      const [proj, bu, cat, negTpl] = await Promise.allSettled([projTask, buTask, catTask, negTplTask]);
      if (proj.status === 'fulfilled' && proj.value) $page.variables.projectNumberArray = proj.value;
      if (bu.status === 'fulfilled' && bu.value) $page.variables.businessUnitArray = bu.value;
      if (cat.status === 'fulfilled' && cat.value) $page.variables.itemCategoryArray = cat.value;
      if (negTpl.status === 'fulfilled' && Array.isArray(negTpl.value)) {
        // Keep the raw templates (mapped to legacy field names the dropdowns bind to). Type/Style
        // are derived per-BU in loadNegLovs (when the drawer opens and the BU is known) so the user
        // only sees combinations VALID for their BU — otherwise CreateNegotiationFromTemplate fails
        // (PON-2085752 'style isn't valid for type'). Verified a valid US1 template creates fine.
        $page.variables.negTemplatesAll = negTpl.value.map((t) => ({
          negotiation_display_name: t.NegotiationType,
          style_name: t.NegotiationStyle,
          auction_title: t.NegotiationTemplate,
          negotiation_type_id: t.NegotiationTypeId,
          po_style_id: t.POStyleId,
          auction_header_id: t.AuctionHeaderId,
          procurement_bu: t.ProcurementBU,
          global_flag: t.GlobalTemplateFlag === true || t.GlobalTemplateFlag === 'true'
        })).filter((t) => t.negotiation_display_name && t.style_name && t.auction_title);
      }

      // Force a fresh execution-lines reload on every page entry. filterChain caches lines per
      // project (skips reload when the project is unchanged), so returning to this page after a
      // plan line was marked Ready for Procurement / a PR/PO/Neg was created elsewhere would
      // otherwise show stale rows. Clearing lastProjectNumber makes filterChain re-fetch.
      $page.variables.lastProjectNumber = null;
      try { await Actions.callChain(context, { chain: 'filterChain' }); } catch (e) { /* grid best-effort */ }
    }
  }

  return VbEnterChain;
});
