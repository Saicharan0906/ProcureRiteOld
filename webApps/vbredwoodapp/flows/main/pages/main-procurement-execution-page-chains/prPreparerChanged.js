/* Copyright (c) 2026, Oracle and/or its affiliates */
define(['vb/action/actionChain'], (ActionChain) => {
  'use strict';

  /** Capture the selected Preparer's display name (the id is two-way bound to prForm.preparerId). */
  class PrPreparerChanged extends ActionChain {
    async run(context, { detail }) {
      const { $page } = context;
      if (!$page.variables.prDrawerOpen) return;
      // value-item-changed delivers the selected row in detail.value (ItemContext {data,key}).
      const ctx = detail && (detail.value || detail.itemContext);
      const data = ctx && ctx.data;
      const f = Object.assign({}, $page.variables.prForm);
      if (data) { f.preparerId = data.person_id; f.preparer = data.person_name; }
      else if (ctx && ctx.key != null) { f.preparerId = ctx.key; }
      $page.variables.prForm = f;
    }
  }

  return PrPreparerChanged;
});
