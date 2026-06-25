/* Copyright (c) 2026, Oracle and/or its affiliates */
define(['vb/action/actionChain', 'vb/action/actions'], (ActionChain, Actions) => {
  'use strict';

  /**
   * Refresh (toolbar) — reload the current project's execution lines from ORDS on demand (picks up
   * new requisition/PO numbers + any line changes). filterChain only re-fetches when the project
   * NUMBER changes (it caches per project), so a plain re-run would just re-filter cached rows; we
   * flip lastProjectNumber to a sentinel to FORCE a re-fetch. (The line Status stays the app
   * lifecycle 'Ready for Procurement', same as the old app; Oracle req/PO approval status lives on
   * the Oracle Requisition / Oracle PO pages.)
   */
  class RefreshExec extends ActionChain {
    async run(context) {
      const { $page } = context;
      if (!$page.variables.lastProjectNumber) {
        await Actions.fireNotificationEvent(context, { summary: 'Refresh', message: 'Select a project first.', severity: 'warning', type: 'warning', displayMode: 'transient' });
        return;
      }
      $page.variables.lastProjectNumber = ' __refresh__';
      try { await Actions.callChain(context, { chain: 'filterChain' }); } catch (e) { /* best-effort */ }
      await Actions.fireNotificationEvent(context, {
        summary: 'Refreshed', message: 'Reloaded the project’s execution lines.',
        severity: 'confirmation', type: 'confirmation', displayMode: 'transient'
      });
    }
  }

  return RefreshExec;
});
