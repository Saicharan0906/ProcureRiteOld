/* Copyright (c) 2026, Oracle and/or its affiliates */
define(['vb/action/actionChain', 'vb/action/actions'], (ActionChain, Actions) => {
  'use strict';

  /**
   * Banner secondary actions: Create Execution Project / Hold / Release Hold.
   * Placeholder acknowledgements for now (transient toast via fireNotificationEvent).
   * Selection (selectedKeys) will drive the real Fusion/ORDS calls in a later phase.
   * detail is passed through the eventListener parameters (detail.secondaryItem).
   */
  class SecondaryActionChain extends ActionChain {
    async run(context, { detail }) {
      const id = (typeof detail === 'string') ? detail
        : (detail && (detail.secondaryItem || detail.actionId || detail.id || detail.key));

      // Print: open the browser print dialog (no backend).
      if (id === 'print') {
        try {
          if (context.$page.functions && typeof context.$page.functions.printPage === 'function') {
            context.$page.functions.printPage();
          } else if (typeof window !== 'undefined' && window.print) {
            window.print();
          }
        } catch (e) { /* noop */ }
        return;
      }

      const labels = {
        createExecutionProject: 'Create Execution Project',
        hold: 'Hold',
        releaseHold: 'Release Hold'
      };
      const label = labels[id] || ('Action: ' + id);

      await Actions.fireNotificationEvent(context, {
        summary: label,
        message: label + ' — coming soon.',
        severity: 'info', type: 'info', displayMode: 'transient'
      });
    }
  }

  return SecondaryActionChain;
});
