/* Copyright (c) 2026, Oracle and/or its affiliates */
define(['vb/action/actionChain'], (ActionChain) => {
  'use strict';

  /** Close the Communication History drawer. */
  class CloseComms extends ActionChain {
    async run(context) {
      context.$page.variables.commsDrawerOpen = false;
    }
  }

  return CloseComms;
});
