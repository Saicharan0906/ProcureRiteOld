/* Copyright (c) 2026, Oracle and/or its affiliates */
define([
  'vb/action/actionChain',
  'vb/action/actions'
], (ActionChain, Actions) => {
  'use strict';

  /** Save a new PO activity for the last-opened expedite line.
   *  POSTs PDSCBUDetails/postPDSCPOAdditonalDetails (ORDS), then reloads the
   *  activities for the same row (poActRow) and clears the Add Activity form.
   *  Best-effort. */
  class SavePoActivity extends ActionChain {
    async run(context) {
      const { $page, $application } = context;
      const row = $page.variables.poActRow || {};
      const f = $page.variables.poActForm || {};

      const action = (f.ACTION_DETAILS || '').trim();
      if (!action) {
        await Actions.fireNotificationEvent(context, {
          summary: 'Please enter an Activity before saving.',
          type: 'warning',
          displayMode: 'transient'
        });
        return;
      }

      // Body mirrors the old app's getPODetailsPayload() shape for postPDSCPOAdditonalDetails.
      const body = {
        PO_NUMBER: row.purchasing_document_number || row.po_number || null,
        ACTION_DETAILS: action,
        PLANNED_DATE: f.PLANNED_DATE || null,
        ASSIGNEE: f.ASSIGNEE || null,
        STATUS: f.STATUS || null,
        ACTUAL_DATE: f.ACTUAL_DATE || null,
        PO_ADD_ID: null,
        PO_HEADER_ID: row.po_header_id || null,
        EXPEDITE_WORKBENCH_ID: row.expedite_workbench_id,
        pno: 1,
        OUTCOME_REMARKS: f.OUTCOME_REMARKS || null
      };

      try {
        const resp = await Actions.callRest(context, {
          endpoint: 'PDSCBUDetails/postPDSCPOAdditonalDetails',
          body: body,
          headers: {
            R_PAGE_NAME: 'Expedite Workbench',
            R_TRACE_ID: ($application.variables && $application.variables.traceIdDisplay) || null,
            R_USER_NAME: ($application.variables && $application.variables.user) || null
          }
        });
        if (!resp || !resp.ok) {
          const msg = (resp && resp.body && (resp.body.detail || resp.body.message)) ||
            (resp && resp.statusText) || 'Failed to save activity.';
          throw new Error(msg);
        }

        // Clear the form.
        $page.variables.poActForm = {
          ACTION_DETAILS: '', ASSIGNEE: '', PLANNED_DATE: '', STATUS: '', OUTCOME_REMARKS: '', ACTUAL_DATE: ''
        };

        // Reload activities for the same row.
        try {
          const r = await Actions.callRest(context, {
            endpoint: 'PDSCBUDetails/getPDSCPOAdditonalDetails',
            uriParams: { p_expedite_workbench_id: row.expedite_workbench_id }
          });
          $page.variables.poActArray = (r && r.body && Array.isArray(r.body.items)) ? r.body.items : [];
        } catch (e) { /* keep existing activities on reload failure */ }

        await Actions.fireNotificationEvent(context, {
          summary: 'PO activity saved.',
          type: 'confirmation',
          displayMode: 'transient'
        });
      } catch (error) {
        await Actions.fireNotificationEvent(context, {
          summary: 'Could not save activity',
          message: (error && error.message) || 'Unexpected error.',
          type: 'error',
          displayMode: 'transient'
        });
      }
    }
  }

  return SavePoActivity;
});
