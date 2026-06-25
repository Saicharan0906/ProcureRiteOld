/* Copyright (c) 2026, Oracle and/or its affiliates */
define(['vb/action/actionChain', 'vb/action/actions'], (ActionChain, Actions) => {
  'use strict';

  /**
   * Load the PO drawer header LOVs:
   *  - Currency  -> Fusion currenciesLOV (CurrencyCode)
   *  - Buyer     -> Fusion procurementAgents (Agent)
   *  - Bill-To   -> Fusion inventoryOrganizationsLOV (OrganizationName)
   *  - Supplier  -> Fusion suppliers (Supplier / SupplierId / SupplierNumber). The Site + Email
   *                 cascade (poSupplierChanged) now joins on the Fusion SupplierId via
   *                 suppliers/{SupplierId}/child/sites + /contacts, so the whole Supplier set is
   *                 direct Fusion REST (no ORDS).
   * Cached per BU. All four LOVs are direct Fusion REST only.
   */
  class LoadPoLovs extends ActionChain {
    async run(context) {
      const { $application, $page } = context;
      const user = $application.variables.user || 'ProcureRite';
      const bu = ($page.variables.planHeader && $page.variables.planHeader.businessUnit) || '';
      const items = (r) => (r && r.body && Array.isArray(r.body.items)) ? r.body.items : [];

      if ($page.variables.poLovsLoadedFor === bu && ($page.variables.poSupplierArray || []).length) return;

      const [cur, buyer, billTo, sup] = await Promise.allSettled([
        Actions.callRest(context, { endpoint: 'FusionFSCM/getCurrencies', uriParams: { limit: 300, onlyData: true, fields: 'CurrencyCode,Name' } }),
        Actions.callRest(context, { endpoint: 'FusionFSCM/getProcurementAgents', uriParams: { limit: 500, onlyData: true, fields: 'AgentId,Agent' } }),
        Actions.callRest(context, { endpoint: 'FusionFSCM/getInventoryOrgs', uriParams: { limit: 350, onlyData: true, fields: 'OrganizationId,OrganizationCode,OrganizationName' } }),
        Actions.callRest(context, { endpoint: 'FusionFSCM/getSuppliers', uriParams: { limit: 500, onlyData: true, fields: 'Supplier,SupplierId,SupplierNumber' } })
      ]);

      if (cur.status === 'fulfilled') $page.variables.poCurrencyArray = items(cur.value);
      if (buyer.status === 'fulfilled') $page.variables.poBuyerArray = items(buyer.value);
      if (billTo.status === 'fulfilled') $page.variables.poBillToArray = items(billTo.value);
      if (sup.status === 'fulfilled') {
        const seen = Object.create(null);
        $page.variables.poSupplierArray = items(sup.value)
          .map((s) => ({ vendor_name: s.Supplier, vendor_id: s.SupplierId != null ? s.SupplierId : null, vendor_number: s.SupplierNumber != null ? s.SupplierNumber : null }))
          .filter((s) => s.vendor_name != null && s.vendor_name !== '' && !seen[s.vendor_name] && (seen[s.vendor_name] = true));
      }
      $page.variables.poLovsLoadedFor = bu;
    }
  }

  return LoadPoLovs;
});
