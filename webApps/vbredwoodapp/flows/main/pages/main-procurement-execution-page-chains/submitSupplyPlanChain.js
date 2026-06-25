/* Copyright (c) 2026, Oracle and/or its affiliates */
define(['vb/action/actionChain', 'vb/action/actions'], (ActionChain, Actions) => {
  'use strict';

  // Turn an OIC failure into a SHORT, dismissible message. The OIC gateway returns a full HTML
  // error page for 401/500, which (a) is unreadable and (b) bloats the notification so its close
  // button is hard to hit — so collapse HTML/known statuses to one line.
  function oicError(res) {
    const status = res && (res.status || (res.body && res.body.status));
    const b = res && res.body;
    if (String(status) === '401' || (typeof b === 'string' && /401|Unauthorized/i.test(b))) {
      return 'OIC returned 401 Unauthorized — the Initiate Supply Plan integration credentials are not configured for this environment. Set valid OIC credentials on the PDSC_OIC backend in VB Studio.';
    }
    if (typeof b === 'string' && /<html|<!doctype/i.test(b)) {
      return 'OIC call failed (HTTP ' + (status || 'error') + '). Check the FORECAST_FBDI integration is active and its credentials are set.';
    }
    return (b && (b.detail || b.message)) || (typeof b === 'string' && b.trim() ? b.trim() : null)
      || (res && res.statusText) || 'Supply plan did not return — check the OIC connection.';
  }

  /**
   * Submit the Supply Plan dialog: build the full Forecast FBDI payload for the selected
   * execution lines (page fn buildForecastPayload) and POST it to the OIC integration
   * (PDSC_OIC/initiateForecast -> PDSC_PAAS_EXT/FORECAST_FBDI_INT/1.0/Forecast), mirroring the
   * original app's createInitialSupply chain. Forecasts can only be loaded via FBDI/OIC — there
   * is no synchronous Fusion REST resource for it — so this is the correct (server) path.
   * On failure, log to ORDS (postPDSCOrclRestApi) and surface the real message.
   */
  class SubmitSupplyPlanChain extends ActionChain {
    async run(context) {
      const { $application, $page } = context;
      const user = $application.variables.user || 'ProcureRite';
      const PAGE = 'procurement-execution';
      const form = $page.variables.supplyPlanForm || {};

      // Mandatory fields (parity with the old validation group).
      if (!form.SourceSystemCode || !form.BucketType || !form.ForecastDesignator) {
        await Actions.fireNotificationEvent(context, {
          summary: 'Initiate Supply Plan', message: 'Source System, Bucket Type and Forecast Designator are required.',
          severity: 'warning', type: 'warning', displayMode: 'persist'
        });
        return;
      }

      const all = $page.variables.execLinesArray || [];
      const rows = $page.functions.execSelectedRows($page.variables.gridSelection, all);
      if (!rows.length) {
        await Actions.fireNotificationEvent(context, { summary: 'Initiate Supply Plan', message: 'Select one or more lines first.', severity: 'warning', type: 'warning', displayMode: 'persist' });
        return;
      }

      const payload = $page.functions.buildForecastPayload(form, rows);
      const hdrs = { 'R_PAGE_NAME': PAGE, 'R_TRACE_ID': $application.variables.traceIdDisplay || null, 'R_USER_NAME': user };

      try {
        const res = await Actions.callRest(context, { endpoint: 'PDSC_OIC/initiateForecast', body: payload, headers: hdrs });
        if (!res || res.ok === false) {
          throw new Error(oicError(res));
        }
        await Actions.fireNotificationEvent(context, {
          summary: 'Initiate Supply Plan',
          message: 'Supply plan initiated for ' + payload.items.length + ' line(s).',
          severity: 'confirmation', type: 'confirmation', displayMode: 'transient'
        });
        try { await Actions.callComponentMethod(context, { selector: '#supplyPlanDialog', method: 'close' }); } catch (e) { /* best-effort */ }
      } catch (error) {
        const errMessage = (error && error.message) || JSON.stringify(error);
        try {
          await Actions.callRest(context, {
            endpoint: 'PDSCBUDetails/postPDSCOrclRestApi', headers: hdrs,
            body: { p_api_name: '/PDSC_PAAS_EXT/FORECAST_FBDI_INT/1.0/Forecast', p_debug_message: errMessage }
          });
        } catch (e) { /* logging is best-effort */ }
        await Actions.fireNotificationEvent(context, {
          summary: 'Initiate Supply Plan failed', message: errMessage, severity: 'error', type: 'error', displayMode: 'persist'
        });
      }
    }
  }

  return SubmitSupplyPlanChain;
});
