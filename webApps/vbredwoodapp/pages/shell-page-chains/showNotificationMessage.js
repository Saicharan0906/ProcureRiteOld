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

  class showNotificationMessage extends ActionChain {

    /**
     * @param {Object} context
     * @param {Object} params
     * @param {{summary:string,message:string,displayMode:string,type:string,key:string,target:string}} params.event
     */
    async run(context, { event }) {
      const { $page } = context;

      // IDs must be consistent STRINGS that match keyAttributes "id" — otherwise the ADP
      // remove (auto-dismiss + manual close) can't find the row and the banner stays stuck.
      // messageId started undefined and numeric ++ produced NaN keys (see VBCS notes), which is
      // why clicking the close (X) did nothing.
      const notifType = event.severity || event.type;
      const msgId = String($page.variables.messageId);
      $page.variables.messageId = String(parseInt($page.variables.messageId, 10) + 1);

      let msg = {
        messageType: notifType === "confirmation" ? "general-success" : "general-" + notifType,
        primaryText: event.summary,
        secondaryText: event.message,
        id: msgId
      };

      await Actions.fireDataProviderEvent(context, {
        target: $page.variables.messagesBannerADP,
        add: {
          data: msg,
        },
      });

      // JS Actions.fireNotificationEvent doesn't forward displayMode, so treat anything that
      // isn't explicitly 'persist' as transient (auto-dismiss after 5s).
      if (event.displayMode !== "persist") {
        setTimeout(() => {
          Actions.fireDataProviderEvent(context, {
            target: $page.variables.messagesBannerADP,
            remove: {
              keys: [msgId],
            },
          });
        }, 5000);
      }


    }
  }

  return showNotificationMessage;
});
