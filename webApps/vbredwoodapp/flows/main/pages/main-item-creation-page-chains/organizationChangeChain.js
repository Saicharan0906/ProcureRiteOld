/* Copyright (c) 2026, Oracle and/or its affiliates */
define(['vb/action/actionChain'], (ActionChain) => {
  'use strict';

  /**
   * Organization select changed (ported from the original SelectValueItemChangeChain):
   * capture the chosen org's OrganizationCode into the form so the child itemsV2 payload
   * (createchild) and the ORDS persist body (savedata) can use it.
   */
  class OrganizationChangeChain extends ActionChain {
    async run(context, { data }) {
      const { $page } = context;
      $page.variables.form.organizationcode = data ? data.OrganizationCode : null;
    }
  }

  return OrganizationChangeChain;
});
