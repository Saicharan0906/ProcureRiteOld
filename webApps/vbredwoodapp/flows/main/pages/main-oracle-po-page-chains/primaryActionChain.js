/* Copyright (c) 2026, Oracle and/or its affiliates */
define(['vb/action/actionChain', 'vb/action/actions'], (ActionChain, Actions) => {
  'use strict';
  /** Export (placeholder toast; wire to xlsx export later). */
  class PrimaryActionChain extends ActionChain {
    async run(context) {
      await Actions.fireNotificationEvent(context, {
        summary: 'Export', message: 'Exporting purchase order lines to Excel…',
        severity: 'info', type: 'info', displayMode: 'transient'
      });
    }
  }
  return PrimaryActionChain;
});
