/* Copyright (c) 2026, Oracle and/or its affiliates */
define([
  'vb/action/actionChain',
  'vb/action/actions'
], (ActionChain, Actions) => {
  'use strict';

  /**
   * Best-effort load of supply plan exceptions. The old app used a
   * businessObjects/getall_SupplyExceptions service that does NOT exist in this app,
   * so the call is wrapped in try/catch; on any failure (or empty body) the arrays are
   * left empty and the grid shows its noData empty state. No service is invented.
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

  class VbEnterChain extends ActionChain {
    async run(context) {
      const { $application, $page } = context;
      $application.variables.activeNavTab = 'main-supply-plan-exceptions';

      const rows = await loadExceptions(context);
      $page.variables.exceptionsAllArray = rows;
      $page.variables.exceptionsArray = rows;
    }
  }

  return VbEnterChain;
});
