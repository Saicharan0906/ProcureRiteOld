/* Copyright (c) 2026, Oracle and/or its affiliates */
define([
  'vb/action/actionChain',
  'vb/action/actions'
], (ActionChain, Actions) => {
  'use strict';

  // Single-page Fusion LOV fetch (these dev20 ops return a flat items[] list).
  async function fetchItems(context, endpoint, uriParams) {
    try {
      const r = await Actions.callRest(context, { endpoint, uriParams: Object.assign({ limit: 200, onlyData: true }, uriParams || {}) });
      const b = r && r.body;
      return (b && Array.isArray(b.items)) ? b.items : [];
    } catch (e) { return []; }
  }

  // Map an items[] list to dedup'd { value, label } options for an oj-select-single.
  function opts(arr, valueField, labelField) {
    const seen = Object.create(null);
    const out = [];
    for (let i = 0; i < arr.length; i++) {
      const v = arr[i][valueField];
      const l = labelField ? arr[i][labelField] : v;
      if (v == null || v === '' || seen[v]) continue;
      seen[v] = 1;
      out.push({ value: v, label: l });
    }
    return out;
  }

  /**
   * Page enter: populate every form LOV (mirrors the old item-creation page).
   *   - Business Unit / Organization / Template / Lifecycle / UOM from Fusion REST (dev20)
   * UOM mirrors the original PageVbEnterChain (getUnitsOfMeasure, dedup by UOMClassName).
   * Lifecycle phases are nested under getLifeCyclePhase items[0].lookupCodes[].Meaning.
   */
  class VbEnterChain extends ActionChain {
    async run(context) {
      const { $application, $page } = context;
      $application.variables.activeNavTab = 'main-item-creation';

      const [bu, org, tmpl, life, uom] = await Promise.allSettled([
        fetchItems(context, 'dev20/getPrjBusinessUnitsLOV', { fields: 'BusinessUnitName,BusinessUnitId' }),
        fetchItems(context, 'dev20/getInventoryOrganizationsLOV', { fields: 'OrganizationId,OrganizationCode,OrganizationName' }),
        fetchItems(context, 'dev20/getItemTemplates', { fields: 'TemplateName' }),
        fetchItems(context, 'dev20/getLifeCyclePhase', {}),
        fetchItems(context, 'dev20/getUnitsOfMeasure', { fields: 'UOMCode,UOM,Description,UOMClassName', limit: 500 })
      ]);

      const v = (s) => (s.status === 'fulfilled' && s.value) ? s.value : [];

      $page.variables.businessUnitArray = opts(v(bu), 'BusinessUnitName');
      // Keep OrganizationCode on each option so the org-change listener can read it.
      $page.variables.organizationArray = (function () {
        const seen = Object.create(null);
        const out = [];
        const list = v(org);
        for (let i = 0; i < list.length; i++) {
          const o = list[i];
          if (o.OrganizationName == null || seen[o.OrganizationName]) continue;
          seen[o.OrganizationName] = 1;
          out.push({ value: o.OrganizationName, label: o.OrganizationName, OrganizationCode: o.OrganizationCode, OrganizationId: o.OrganizationId });
        }
        return out;
      })();
      $page.variables.templateArray = opts(v(tmpl), 'TemplateName');

      // Lifecycle phases: genericLookups?expand=lookupCodes nests the phases under
      // items[0].lookupCodes[] (Meaning = display label, e.g. "Design"/100). It is
      // NOT "lookupValues" — reading that left the dropdown permanently empty.
      const lifeRows = v(life);
      const lr = lifeRows[0] || {};
      const lv = Array.isArray(lr.lookupCodes) ? lr.lookupCodes
               : (Array.isArray(lr.LookupCodes) ? lr.LookupCodes : []);
      $page.variables.lifecycleArray = opts(lv, 'Meaning');

      // Map to the UOM NAME (Description, e.g. "Each") — that's what itemsV2 PrimaryUOMValue
      // accepts; the old UOMClassName (a class like "Quantity") was rejected on create.
      $page.variables.uomArray = opts(v(uom), 'Description');

      // Seed a unique item number so the user never has to invent one (still editable).
      try { await Actions.callChain(context, { chain: 'generateNumberChain' }); } catch (e) { /* best-effort */ }
    }
  }

  return VbEnterChain;
});
