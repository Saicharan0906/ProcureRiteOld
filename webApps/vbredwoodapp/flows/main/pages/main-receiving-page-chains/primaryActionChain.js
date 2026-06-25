/* Copyright (c) 2026, Oracle and/or its affiliates */
define(['vb/action/actionChain', 'vb/action/actions'], (ActionChain, Actions) => {
  'use strict';
  /** Create Receipt (placeholder toast; real receipt creation + editable qty/receipt cells
   *  are a deferred follow-up — the grid is read-only for now). */
  class PrimaryActionChain extends ActionChain {
    async run(context) {
      await Actions.fireEvent(context, {
        event: 'application:spShowToast',
        payload: { detail: { message: 'Create Receipt — coming soon.' } }
      });
    }
  }
  return PrimaryActionChain;
});
