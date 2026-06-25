/* Copyright (c) 2026, Oracle and/or its affiliates */
define(['vb/action/actionChain', 'vb/action/actions'], (ActionChain, Actions) => {
  'use strict';

  /**
   * Supplier cascade for the Add/Edit drawer: when a supplier is chosen, load its contact emails
   * (Fusion suppliers/{SupplierId}/child/contacts) into supplierEmailArray so the Supplier Email
   * field is a populated dropdown — matching the old plan page. Keyed on the Fusion SupplierId
   * carried on the supplier LOV row (vendor_id).
   */
  class PlanSupplierChanged extends ActionChain {
    async run(context, { detail }) {
      const { $page } = context;
      const items = (r) => (r && r.body && Array.isArray(r.body.items)) ? r.body.items : [];
      if (!$page.variables.drawerOpen) return;

      // value-item-changed delivers the selected row in detail.value (ItemContext {data,key}).
      const ctx = detail && (detail.value || detail.itemContext);
      const data = ctx && ctx.data;
      const vendorName = data ? data.vendor_name : (ctx && ctx.key != null ? ctx.key : '');
      if (!vendorName) return;

      // Re-entry guard (the email reset would otherwise re-fire this cascade).
      if ($page.variables.planLoadedSupplier === vendorName) return;
      $page.variables.planLoadedSupplier = vendorName;

      let supplierId = data ? data.vendor_id : null;
      if (supplierId == null) {
        const m = ($page.variables.supplierArray || []).find((s) => s.vendor_name === vendorName);
        supplierId = m ? m.vendor_id : null;
      }

      $page.variables.supplierEmailArray = [];
      if (supplierId == null) return;

      try {
        const r = await Actions.callRest(context, {
          endpoint: 'FusionFSCM/getSupplierContacts',
          uriParams: { SupplierId: String(supplierId), onlyData: true, limit: 200, fields: 'Email,FirstName,LastName' }
        });
        const seen = Object.create(null);
        const out = [];
        items(r).forEach((c) => { if (c.Email && !seen[c.Email]) { seen[c.Email] = 1; out.push({ supplier_email_address: c.Email }); } });
        $page.variables.supplierEmailArray = out;
      } catch (e) { /* leave empty on error */ }
    }
  }

  return PlanSupplierChanged;
});
