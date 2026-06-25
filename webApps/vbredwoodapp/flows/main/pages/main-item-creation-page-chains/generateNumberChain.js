/* Copyright (c) 2026, Oracle and/or its affiliates */
define(['vb/action/actionChain', 'vb/action/actions'], (ActionChain, Actions) => {
  'use strict';

  /**
   * Auto-generate a unique Item Number so users don't have to invent/look one up by hand.
   * The value can be anything as long as it's unique, so we use a readable prefix + timestamp
   * (to the second) + a 2-digit random guard against same-second double-clicks — no Fusion
   * lookup needed. The field stays editable, so the user can still override it. Reassigns the
   * whole form object (preserving the other fields) so the oj-input-text binding refreshes.
   */
  class GenerateNumberChain extends ActionChain {
    async run(context) {
      const { $page } = context;
      const d = new Date();
      const p = (n) => String(n).padStart(2, '0');
      const stamp = '' + d.getFullYear() + p(d.getMonth() + 1) + p(d.getDate())
        + p(d.getHours()) + p(d.getMinutes()) + p(d.getSeconds());
      const rnd = String(Math.floor(Math.random() * 90) + 10); // 2 digits
      const itemNumber = 'RITE-' + stamp + rnd;
      $page.variables.form = Object.assign({}, $page.variables.form || {}, { itemNumber: itemNumber });
    }
  }

  return GenerateNumberChain;
});
