/* Copyright (c) 2026, Oracle and/or its affiliates */
define(['vb/action/actionChain'], (ActionChain) => {
  'use strict';

  /**
   * Line Type selected: capture the LineTypeId for the save payload.
   * Mirrors the original linetypeValueChangeChain.
   *
   * @param {Object} context
   * @param {Object} params
   * @param {any} params.data
   */
  class LineTypeChangeChain extends ActionChain {
    async run(context, { data } = {}) {
      const { $page } = context;
      if (data && data.LineTypeId != null) {
        $page.variables.headerObj.rfq.linetypeId = data.LineTypeId;
      }
    }
  }

  return LineTypeChangeChain;
});
