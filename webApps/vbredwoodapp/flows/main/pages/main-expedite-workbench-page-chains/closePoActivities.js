/* Copyright (c) 2026, Oracle and/or its affiliates */
define(['vb/action/actionChain'], (ActionChain) => {
  'use strict';

  /** Close the PO Activities drawer. */
  class ClosePoActivities extends ActionChain {
    async run(context) {
      context.$page.variables.poActDrawerOpen = false;
    }
  }

  return ClosePoActivities;
});
