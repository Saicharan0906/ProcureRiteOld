/* Copyright (c) 2026, Oracle and/or its affiliates */
define([
  'vb/action/actionChain',
  'vb/action/actions'
], (ActionChain, Actions) => {
  'use strict';

  /** Add a communication note for the last-opened expedite line.
   *  POSTs PDSCBUDetails/postPDSCCommunicationLog (ORDS), then reloads the
   *  communication log for the same row (commsRow) and clears commNote.
   *  Best-effort: errors surface as a toast, drawer stays open. */
  class AddCommNote extends ActionChain {
    async run(context) {
      const { $page, $application } = context;
      const row = $page.variables.commsRow || {};
      const note = ($page.variables.commNote || '').trim();
      const user = ($application.user && $application.user.fullName) || $application.variables.user || null;

      if (!note) {
        await Actions.fireNotificationEvent(context, {
          summary: 'Please enter a note before saving.',
          type: 'warning',
          displayMode: 'transient'
        });
        return;
      }

      // Body mirrors the old app's saveNotes() payload for postPDSCCommunicationLog.
      const body = {
        EXPEDITE_WORKBENCH_ID: row.expedite_workbench_id,
        EXECUTE_ID: row.execute_id,
        COMMUNICATION_METHOD: 'Notes',
        EMAIL_TO: null,
        EMAIL_CC: null,
        BODY_NOTES: note,
        EMAIL_ATTACHMENT: null,
        CREATED_BY: user,
        SUBJECT: 'Note',
        COMMENTS: note
      };

      try {
        const resp = await Actions.callRest(context, {
          endpoint: 'PDSCBUDetails/postPDSCCommunicationLog',
          body: body,
          headers: {
            R_PAGE_NAME: 'Expedite Workbench',
            R_TRACE_ID: ($application.variables && $application.variables.traceIdDisplay) || null,
            R_USER_NAME: ($application.variables && $application.variables.user) || user
          }
        });
        if (!resp || !resp.ok) {
          const msg = (resp && resp.body && (resp.body.detail || resp.body.message)) ||
            (resp && resp.statusText) || 'Failed to save note.';
          throw new Error(msg);
        }

        $page.variables.commNote = '';

        // Reload the communication log for the same row.
        try {
          const r = await Actions.callRest(context, {
            endpoint: 'PDSCBUDetails/getPDSCCommunicationLog',
            uriParams: { P_EXPEDITE_WORKBENCH_ID: row.expedite_workbench_id }
          });
          $page.variables.commsArray = (r && r.body && Array.isArray(r.body.items)) ? r.body.items : [];
        } catch (e) { /* keep existing log on reload failure */ }

        await Actions.fireNotificationEvent(context, {
          summary: 'Note added.',
          type: 'confirmation',
          displayMode: 'transient'
        });
      } catch (error) {
        await Actions.fireNotificationEvent(context, {
          summary: 'Could not add note',
          message: (error && error.message) || 'Unexpected error.',
          type: 'error',
          displayMode: 'transient'
        });
      }
    }
  }

  return AddCommNote;
});
