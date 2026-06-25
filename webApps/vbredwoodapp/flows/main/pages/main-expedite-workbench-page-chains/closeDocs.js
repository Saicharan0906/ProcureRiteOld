/* Copyright (c) 2026, Oracle and/or its affiliates */
define(['vb/action/actionChain'], (ActionChain) => {
  'use strict';

  /** Close the Documents drawer. */
  class CloseDocs extends ActionChain {
    async run(context) {
      context.$page.variables.docsDrawerOpen = false;
    }
  }

  return CloseDocs;
});
