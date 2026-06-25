/* Copyright (c) 2026, Oracle and/or its affiliates */
define(['vb/action/actionChain', 'vb/action/actions'], (ActionChain, Actions) => {
  'use strict';

  /**
   * Read-only guard for the data-grid before-edit: block edit on the read-only columns
   * (0 Line #, 1 Task #, 2 Task Name, 3 Item #); all other columns enter edit normally.
   */
  class GridBeforeEdit extends ActionChain {
    async run(context, { event }) {
      const cc = event && event.detail && event.detail.cellContext;
      const col = (cc && cc.indexes) ? cc.indexes.column : -1;
      if (event && typeof event.preventDefault === 'function' && (col === 0 || col === 1 || col === 2 || col === 3)) {
        event.preventDefault();
      }
    }
  }

  return GridBeforeEdit;
});
