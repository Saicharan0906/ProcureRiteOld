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
   * Load the Add/Edit drawer LOVs for the selected project/BU.
   *
   * Each LOV is REST-first with an ORDS fallback (template for the other pages). The page's
   * ADP/cascade contract is preserved exactly — rows carry the legacy field names:
   *   - Item            : FusionFSCM/getItems (itemsV2) -> ORDS getPDSCItemDetails
   *                       (rows need item_number / description / unit_of_measure / item_onhand)
   *   - Supplier        : FusionFSCM/getSuppliers -> ORDS getPDSCSupplierDetails  (row: vendor_name)
   *   - Expenditure Type: FusionFSCM/getExpenditureTypes -> ORDS getPDSCEXPTypes
   *                       (rows need expenditure_type_name / expenditure_type_id)
   *   - Inventory Org   : dev20/getInventoryOrganizationsLOV -> ORDS getPDSCGetInvOrgsByBU
   *                       (rows need organization_name / organization_id / organization_code)
   *   - Currency        : FusionFSCM/getCurrencies -> ORDS getPDSCCurrencyCode  (row: currency_code)
   * Each LOV is wrapped independently (per-LOV try/catch via restItems) so one failure never
   * blanks the others.
   */
  class LoadDrawerLovs extends ActionChain {
    async run(context) {
      const { $application, $page } = context;
      const user = $application.variables.user || 'ProcureRite';
      const h = $page.variables.planHeader || {};
      const items = (r) => (r && r.body && Array.isArray(r.body.items)) ? r.body.items : [];

      // Cache: skip reload if drawer LOVs already loaded for this project.
      const key = h.projectNumber || '';
      if (key && $page.variables.drawerLovsLoadedFor === key && ($page.variables.currencyArray || []).length) {
        return;
      }

      // NOTE: Item Number is NOT loaded here — it uses the itemSDP server-side type-ahead
      // (Fusion itemsV2 requires a 3+ char starts-with finder, so it can't be pre-listed).
      // All LOVs below are REST only (no ORDS fallback), first 500 rows.

      // --- Supplier: Fusion suppliers ---
      const supTask = (async () => {
        const f = await restItems(context, 'FusionFSCM/getSuppliers', {
          fields: 'Supplier,SupplierId,SupplierNumber',
          limit: 500
        });
        const seen = Object.create(null);
        return f.map((s) => ({ vendor_name: s.Supplier, vendor_id: s.SupplierId != null ? s.SupplierId : null, vendor_number: s.SupplierNumber != null ? s.SupplierNumber : null }))
          .filter((s) => s.vendor_name != null && s.vendor_name !== '' && !seen[s.vendor_name] && (seen[s.vendor_name] = true));
      })();

      // --- Expenditure Type: Fusion expenditureTypesLOV ---
      const expTask = (async () => {
        const f = await restItems(context, 'FusionFSCM/getExpenditureTypes', {
          fields: 'ExpenditureTypeName,ExpenditureTypeId',
          limit: 500
        });
        const seen = Object.create(null);
        return f.map((e) => ({ expenditure_type_name: e.ExpenditureTypeName, expenditure_type_id: e.ExpenditureTypeId != null ? e.ExpenditureTypeId : null }))
          .filter((e) => e.expenditure_type_name != null && e.expenditure_type_name !== '' && !seen[e.expenditure_type_name] && (seen[e.expenditure_type_name] = true));
      })();

      // --- Inventory Org: Fusion dev20/getInventoryOrganizationsLOV ---
      const invTask = (async () => {
        const f = await restItems(context, 'dev20/getInventoryOrganizationsLOV', {
          fields: 'OrganizationId,OrganizationCode,OrganizationName',
          limit: 500
        });
        const seen = Object.create(null);
        return f.map((o) => ({ organization_name: o.OrganizationName, organization_id: o.OrganizationId != null ? o.OrganizationId : null, organization_code: o.OrganizationCode != null ? o.OrganizationCode : '' }))
          .filter((o) => o.organization_name != null && o.organization_name !== '' && !seen[o.organization_name] && (seen[o.organization_name] = true));
      })();

      // --- Currency: Fusion currenciesLOV ---
      const curTask = (async () => {
        const f = await restItems(context, 'FusionFSCM/getCurrencies', { fields: 'CurrencyCode', limit: 500 });
        const seen = Object.create(null);
        return f.map((c) => ({ currency_code: c.CurrencyCode }))
          .filter((c) => c.currency_code != null && c.currency_code !== '' && !seen[c.currency_code] && (seen[c.currency_code] = true));
      })();

      const [sup, exp, inv, cur] = await Promise.allSettled([supTask, expTask, invTask, curTask]);

      if (sup.status === 'fulfilled' && sup.value) $page.variables.supplierArray = sup.value;
      if (exp.status === 'fulfilled' && exp.value) $page.variables.expTypeArray = exp.value;
      if (inv.status === 'fulfilled' && inv.value) $page.variables.invOrgArray = inv.value;
      if (cur.status === 'fulfilled' && cur.value) $page.variables.currencyArray = cur.value;

      $page.variables.drawerLovsLoadedFor = key;
    }
  }

  return LoadDrawerLovs;
});
