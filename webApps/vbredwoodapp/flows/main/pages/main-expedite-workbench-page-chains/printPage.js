/* Copyright (c) 2026, Oracle and/or its affiliates */
define([
  'vb/action/actionChain',
  'vb/action/actions'
], (ActionChain, Actions) => {
  'use strict';

  /** Print the current page via the browser print dialog. */
  class PrintPage extends ActionChain {
    async run(context) {
      const { $page } = context;
      try {
        if ($page.functions && typeof $page.functions.printPage === 'function') {
          $page.functions.printPage();
        } else if (typeof window !== 'undefined' && window.print) {
          window.print();
        }
      } catch (e) {
        await Actions.fireNotificationEvent(context, {
          summary: 'Print not available in this context.',
          type: 'warning',
          displayMode: 'transient'
        });
      }
    }
  }

  return PrintPage;
});
