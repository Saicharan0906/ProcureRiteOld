/* Copyright (c) 2026, Oracle and/or its affiliates */
define(['vb/action/actionChain', 'vb/action/actions'], (ActionChain, Actions) => {
  'use strict';

  /**
   * Supplier cascade: when a supplier is chosen, (re)load its Sites and Emails — now via direct
   * Fusion REST keyed on the Fusion SupplierId (suppliers/{SupplierId}/child/sites and /contacts).
   * The supplier name is two-way bound to poForm.supplier, so this handler must NOT write poForm —
   * reassigning the bound form object inside a value-item-changed handler makes the selects blank
   * out. We only refresh the dependent LOV arrays.
   */
  class PoSupplierChanged extends ActionChain {
    async run(context, { detail }) {
      const { $page } = context;
      const items = (r) => (r && r.body && Array.isArray(r.body.items)) ? r.body.items : [];

      // Only react to a real supplier pick inside the OPEN drawer. The select lives in the
      // always-rendered drawer DOM, so value-item-changed also fires spuriously on page
      // re-renders (e.g. selecting a Project) — ignore those or the cascade loops endlessly.
      if (!$page.variables.poDrawerOpen) return;

      // value-item-changed delivers the selected row in detail.value (ItemContext {data,key}).
      const ctx = detail && (detail.value || detail.itemContext);
      const data = ctx && ctx.data;
      const vendorName = data ? data.vendor_name : (ctx && ctx.key != null ? ctx.key : '');
      if (!vendorName) return;

      // Re-entry guard: only run when the supplier actually changed from the one last loaded.
      if ($page.variables.poLoadedSupplier === vendorName) return;
      $page.variables.poLoadedSupplier = vendorName;

      // Resolve the Fusion SupplierId for the dependent child fetches (from the picked row, or
      // by matching the name in the loaded supplier list).
      let supplierId = data ? data.vendor_id : null;
      if (supplierId == null) {
        const match = ($page.variables.poSupplierArray || []).find((s) => s.vendor_name === vendorName);
        supplierId = match ? match.vendor_id : null;
      }

      // Refresh the dependent LOVs only — do NOT touch poForm (see class comment).
      $page.variables.poSiteArray = [];
      $page.variables.poEmailArray = [];
      if (supplierId == null) return;

      const [sites, contacts] = await Promise.allSettled([
        Actions.callRest(context, { endpoint: 'FusionFSCM/getSupplierSites', uriParams: { SupplierId: String(supplierId), onlyData: true, limit: 200, fields: 'SupplierSite,SupplierSiteId,ProcurementBU,Email,Status' } }),
        Actions.callRest(context, { endpoint: 'FusionFSCM/getSupplierContacts', uriParams: { SupplierId: String(supplierId), onlyData: true, limit: 200, fields: 'Email,FirstName,LastName' } })
      ]);

      // Sites: map to the existing { vendor_site_code, supplier_email_address } shape and show ONLY
      // sites valid for the PO's procurement BU. (Previously it fell back to ALL sites when none
      // matched the BU — that offered out-of-BU sites like "Lee Germany" for US1, which then fail at
      // submit. Better to show nothing + warn so the user picks a supplier that IS set up for the BU.)
      let siteRows = [];
      let noBuSite = false;
      if (sites.status === 'fulfilled') {
        const bu = ($page.variables.planHeader && $page.variables.planHeader.businessUnit) || '';
        const all = items(sites.value)
          .filter((s) => (s.Status == null || s.Status === 'ACTIVE') && s.SupplierSite != null)
          .map((s) => ({ vendor_site_code: s.SupplierSite, supplier_email_address: s.Email != null ? s.Email : '', procurement_bu: s.ProcurementBU }));
        siteRows = bu ? all.filter((s) => s.procurement_bu === bu) : all;
        noBuSite = !!(bu && all.length && !siteRows.length);
      }
      $page.variables.poSiteArray = siteRows;
      if (noBuSite) {
        await Actions.fireNotificationEvent(context, {
          summary: 'No site in this Business Unit',
          message: 'Supplier "' + vendorName + '" has no active site for ' + (($page.variables.planHeader && $page.variables.planHeader.businessUnit) || 'this BU') + '. Choose a supplier with a site in this business unit.',
          severity: 'warning', type: 'warning', displayMode: 'transient'
        });
      }

      // Emails: supplier contacts + any site emails, deduped.
      const seen = Object.create(null);
      const emails = [];
      const add = (e) => { if (e && !seen[e]) { seen[e] = 1; emails.push({ supplier_email_address: e }); } };
      if (contacts.status === 'fulfilled') items(contacts.value).forEach((c) => add(c.Email));
      siteRows.forEach((s) => add(s.supplier_email_address));
      $page.variables.poEmailArray = emails;
    }
  }

  return PoSupplierChanged;
});
