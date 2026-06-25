/* Copyright (c) 2026, Oracle and/or its affiliates */
define(['vb/action/actionChain', 'vb/action/actions'], (ActionChain, Actions) => {
  'use strict';

  /**
   * Reset (ported from the original resetbuttonActionchain): clear the form back to its
   * default value. resetVariables restores $page.variables.form to its declared default.
   */
  class ResetChain extends ActionChain {
    async run(context) {
      await Actions.resetVariables(context, { variables: ['$page.variables.form'] });
      // Re-seed a fresh unique item number after clearing the form.
      try { await Actions.callChain(context, { chain: 'generateNumberChain' }); } catch (e) { /* best-effort */ }
    }
  }

  return ResetChain;
});
