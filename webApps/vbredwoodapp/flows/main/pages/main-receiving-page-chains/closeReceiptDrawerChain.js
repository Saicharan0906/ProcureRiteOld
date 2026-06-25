/* Copyright (c) 2026, Oracle and/or its affiliates */
define(['vb/action/actionChain', 'vb/action/actions'], (ActionChain, Actions) => {
  'use strict';

  /** Close the Create Receipt drawer and clear the form. */
  class CloseReceiptDrawerChain extends ActionChain {
    async run(context) {
      const { $page } = context;
      $page.variables.rcvDrawerOpen = false;
      $page.variables.rcvForm = { received_quantity: null };
    }
  }

  return CloseReceiptDrawerChain;
});
