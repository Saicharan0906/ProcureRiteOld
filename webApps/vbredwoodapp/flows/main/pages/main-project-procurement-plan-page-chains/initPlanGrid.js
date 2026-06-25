/* Copyright (c) 2026, Oracle and/or its affiliates */
define([
  'vb/action/actionChain',
  'vb/action/actions'
], (ActionChain, Actions) => {
  'use strict';

  /**
   * Build / rebuild the data-grid provider via the page-module function
   * ($page.functions.initPlanGridData → ojs/ojarraydataprovider → RowDataGridProvider),
   * exactly as the verified equiprite app does (a chain assigns
   * $variables.<grid> = $page.functions.initGridData(rows)). Re-run whenever
   * planLinesArray is reassigned (vbEnter, filterChain, save/markReady reload).
   * Also snapshot the rows so savePlanGrid can diff which lines were edited.
   */
  class InitPlanGrid extends ActionChain {
    async run(context) {
      const { $page } = context;
      const rows = $page.variables.planLinesArray || [];
      try {
        $page.variables.planGridData = $page.functions.initPlanGridData(rows);
      } catch (e) {
        // Surface a real build error rather than a silent blank grid.
        await Actions.fireNotificationEvent(context, {
          summary: 'Grid build failed',
          message: (e && (e.message || e.name)) || String(e),
          severity: 'error', type: 'error', displayMode: 'persist'
        });
      }
      try {
        $page.variables.planSnapshot = JSON.parse(JSON.stringify(rows));
      } catch (e) {
        $page.variables.planSnapshot = [];
      }
    }
  }

  return InitPlanGrid;
});
