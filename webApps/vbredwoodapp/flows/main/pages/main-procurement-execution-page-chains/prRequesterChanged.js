/* Copyright (c) 2026, Oracle and/or its affiliates */
define(['vb/action/actionChain'], (ActionChain) => {
  'use strict';

  /** Capture the selected Requester's display name (the id is two-way bound to prForm.requesterId). */
  class PrRequesterChanged extends ActionChain {
    async run(context, { detail }) {
      const { $page } = context;
      if (!$page.variables.prDrawerOpen) return;
      // value-item-changed delivers the selected row in detail.value (ItemContext {data,key}).
      const ctx = detail && (detail.value || detail.itemContext);
      const data = ctx && ctx.data;
      const f = Object.assign({}, $page.variables.prForm);
      if (data) { f.requesterId = data.person_id; f.requester = data.person_name; }
      else if (ctx && ctx.key != null) { f.requesterId = ctx.key; }
      $page.variables.prForm = f;
    }
  }

  return PrRequesterChanged;
});
