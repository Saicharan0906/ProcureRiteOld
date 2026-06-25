/* Copyright (c) 2026, Oracle and/or its affiliates */
define(['vb/action/actionChain', 'vb/action/actions'], (ActionChain, Actions) => {
  'use strict';
  /** Export = download the current expedite lines as CSV (client-side, no server round-trip). */
  class PrimaryActionChain extends ActionChain {
    async run(context) {
      const { $page } = context;
      const rows = $page.variables.expediteLinesArray || [];
      if (!rows.length) {
        await Actions.fireNotificationEvent(context, {
          summary: 'Export', message: 'Nothing to export — select a project first.',
          severity: 'warning', type: 'warning', displayMode: 'transient'
        });
        return;
      }
      $page.functions.exportExpediteCsv(rows);
      await Actions.fireNotificationEvent(context, {
        summary: 'Export', message: 'Exported ' + rows.length + ' expedite line(s) to CSV.',
        severity: 'confirmation', type: 'confirmation', displayMode: 'transient'
      });
    }
  }
  return PrimaryActionChain;
});
