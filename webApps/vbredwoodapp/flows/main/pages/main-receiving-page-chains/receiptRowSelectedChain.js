/* Copyright (c) 2026, Oracle and/or its affiliates */
define(['vb/action/actionChain', 'vb/action/actions'], (ActionChain, Actions) => {
  'use strict';

  /** Grid first-selected-row changed -> remember the selected material line (its data). */
  class ReceiptRowSelectedChain extends ActionChain {
    /**
     * @param {Object} context
     * @param {Object} params
     * @param {any} params.rowData  the { key, data } payload of the first selected row
     */
    async run(context, { rowData }) {
      const { $page } = context;
      $page.variables.selectedReceiptRow = (rowData && rowData.data) ? rowData.data : null;
    }
  }

  return ReceiptRowSelectedChain;
});
