/* Copyright (c) 2026, Oracle and/or its affiliates */
define(['vb/action/actionChain'], (ActionChain) => {
  'use strict';

  /** Capture the selected Destination Organization name (the id is two-way bound to prForm.destinationId). */
  class PrDestOrgChanged extends ActionChain {
    async run(context, { detail }) {
      const { $page } = context;
      if (!$page.variables.prDrawerOpen) return;
      // value-item-changed delivers the selected row in detail.value (ItemContext {data,key}).
      const ctx = detail && (detail.value || detail.itemContext);
      const data = ctx && ctx.data;
      const f = Object.assign({}, $page.variables.prForm);
      if (data) { f.destinationId = data.organization_id; f.destinationorgname = data.organization_name; }
      else if (ctx && ctx.key != null) { f.destinationId = ctx.key; }
      $page.variables.prForm = f;
    }
  }

  return PrDestOrgChanged;
});
