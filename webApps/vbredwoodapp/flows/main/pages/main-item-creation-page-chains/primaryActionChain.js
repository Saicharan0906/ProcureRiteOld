/* Copyright (c) 2026, Oracle and/or its affiliates */
define(['vb/action/actionChain', 'vb/action/actions'], (ActionChain, Actions) => {
  'use strict';

  // Best-effort error text from a failed callRest response. Fusion itemsV2 reports failures
  // a few different ways — a top-level detail, a nested o:errorDetails[] list (the actual
  // EGP-#### messages), or a plain-text body — so surface whichever is present instead of a
  // generic "API Error" (that hid the real cause, e.g. the org-privilege message).
  function errFrom(resp) {
    const b = resp && resp.body;
    if (b && typeof b === 'object') {
      const parts = [];
      if (Array.isArray(b['o:errorDetails'])) {
        b['o:errorDetails'].forEach((e) => { if (e && e.detail) parts.push(e.detail); });
      }
      if (b.detail) parts.unshift(b.detail);
      if (parts.length) return parts.join(' ');
      if (b.message) return b.message;
    }
    if (typeof b === 'string' && b.trim()) return b;
    return (resp && resp.statusText) || 'API Error';
  }

  /**
   * Create Item (primary action). Ported from the original itemcreationactionhain.js:
   *   1. validate mandatory fields
   *   2. POST master item (org 000) to Fusion itemsV2 (ItemCreation service)
   *   3. POST org assignment (child) for the chosen inventory org -> itemsV2
   *   4. persist to ORDS (PDSCBUDetails/postPDSCCreateItem) with the 3 R_* headers
   *   5. confirmation toast naming the created item number
   * On any failure: best-effort log to ORDS postPDSCOrclRestApi, then persist error toast.
   */
  class PrimaryActionChain extends ActionChain {
    async run(context) {
      const { $application, $page, $functions } = context;
      const user = $application.variables.user || 'ProcureRite';
      const traceId = $application.variables.traceIdDisplay || null;
      const pageName = 'Item Creation';
      const hdrs = { 'R_PAGE_NAME': pageName, 'R_TRACE_ID': traceId, 'R_USER_NAME': user };

      const form = $page.variables.form || {};

      // Mandatory-field guard (the original relied on oj-validation-group === 'valid').
      // Template is no longer sent to itemsV2 (rejected on this pod), so it's not required.
      const missing = !form.businessUnit || !form.organization ||
        !form.lifecycle || !form.status || !form.uom || !form.itemNumber || !form.description;
      if (missing) {
        await Actions.fireNotificationEvent(context, {
          summary: 'Please Fill All Mandatory Fields',
          severity: 'error', type: 'error', displayMode: 'transient'
        });
        return;
      }

      $page.variables.submitting = true;
      let storeApiName;

      try {
        // 1. Master item at org 000.
        storeApiName = 'ItemCreation/post11_13_18_05ItemsV2';
        const createBody = $functions.createitem(form);
        const response = await Actions.callRest(context, {
          endpoint: 'ItemCreation/post11_13_18_05ItemsV2', body: createBody
        });
        if (!response.ok) throw new Error(errFrom(response));
        const itemId = response.body && response.body.ItemId;
        const itemNumber = (response.body && response.body.ItemNumber) || form.itemNumber;

        // 2. Assign the item to the chosen inventory org.
        storeApiName = 'ItemCreation/post11_13_18_05ItemsV2';
        const childBody = $functions.createchild(form, itemId);
        const response2 = await Actions.callRest(context, {
          endpoint: 'ItemCreation/post11_13_18_05ItemsV2', body: childBody
        });
        if (!response2.ok) throw new Error(errFrom(response2));
        const orgId = response2.body && response2.body.OrganizationId;

        // 3. Persist to ORDS.
        storeApiName = 'PDSCBUDetails/postPDSCCreateItem';
        const saveBody = $functions.savedata(form, itemId, orgId);
        const response3 = await Actions.callRest(context, {
          endpoint: 'PDSCBUDetails/postPDSCCreateItem', body: saveBody, headers: hdrs
        });
        if (!response3.ok) throw new Error(errFrom(response3));

        // 4. Confirmation toast naming the created item.
        await Actions.fireNotificationEvent(context, {
          summary: 'Item Created',
          message: 'Item ' + itemNumber + ' created in PIM.',
          severity: 'confirmation', type: 'confirmation', displayMode: 'transient'
        });

        // 5. Seed a fresh unique number ready for the next item.
        try { await Actions.callChain(context, { chain: 'generateNumberChain' }); } catch (e) { /* best-effort */ }

      } catch (error) {
        const errMessage = (error && error.message) || JSON.stringify(error);
        try {
          await Actions.callRest(context, {
            endpoint: 'PDSCBUDetails/postPDSCOrclRestApi', headers: hdrs,
            body: { p_api_name: storeApiName, p_debug_message: errMessage }
          });
        } catch (e) { /* logging is best-effort */ }
        await Actions.fireNotificationEvent(context, {
          summary: 'ERROR', message: errMessage, severity: 'error', type: 'error', displayMode: 'persist'
        });
      } finally {
        $page.variables.submitting = false;
      }
    }
  }

  return PrimaryActionChain;
});
