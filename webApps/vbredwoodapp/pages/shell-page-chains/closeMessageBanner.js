/* Copyright (c) 2026, Oracle and/or its affiliates */

define([
  'vb/action/actionChain',
  'vb/action/actions',
  'vb/action/actionUtils',
], (
  ActionChain,
  Actions,
) => {
  'use strict';

  class closeMessageBanner extends ActionChain {

    /**
     * @param {Object} context
     */
    async run(context, { event }) {
      const { $page } = context;

      // Coerce to String so the key type matches the stored id (keyAttributes "id" is a string);
      // a number/string mismatch makes the remove find nothing and the banner stays open.
      await Actions.fireDataProviderEvent(context, {
        target: $page.variables.messagesBannerADP,
        remove: {
          keys: [String(event.detail.messageId)],
        },
      });

    }
  }

  return closeMessageBanner;
});
