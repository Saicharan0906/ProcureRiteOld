/* Copyright (c) 2026, Oracle and/or its affiliates */
define(['vb/action/actionChain', 'vb/action/actions'], (ActionChain, Actions) => {
  'use strict';

  /**
   * Actions menu dispatcher: Purchase Requisition / Purchase Order / Negotiation /
   * Initiate Supply Plan. Purchase Requisition is fully wired (opens the PR drawer on the
   * selected ready lines -> Fusion purchaseRequisitions POST). The remaining three still
   * acknowledge with a notification pending their own port (PO -> draftPurchaseOrders,
   * Negotiation -> supplierNegotiations, Initiate Supply Plan -> OIC FORECAST_FBDI).
   */
  class SecondaryActionChain extends ActionChain {
    async run(context, { detail }) {
      const { $page } = context;
      // The general-overview-page secondary-action payload is detail.secondaryItem; read it
      // defensively (string detail, or id/actionId/key variants) so a payload-shape difference
      // can never silently swallow the click.
      const id = (typeof detail === 'string') ? detail
        : (detail && (detail.secondaryItem || detail.actionId || detail.id || detail.key));

      if (id === 'purchaseRequisition') {
        await Actions.callChain(context, { chain: 'openPrDrawer' });
        return;
      }
      if (id === 'purchaseOrder') {
        await Actions.callChain(context, { chain: 'openPoDrawer' });
        return;
      }
      if (id === 'negotiation') {
        await Actions.callChain(context, { chain: 'openNegDrawer' });
        return;
      }
      if (id === 'initiateSupplyPlan') {
        return this.initiateSupplyPlan(context);
      }

      await Actions.fireNotificationEvent(context, {
        summary: 'Action: ' + id, message: 'Unhandled action: ' + id,
        severity: 'info', type: 'info', displayMode: 'transient'
      });
    }

    // Initiate Supply Plan: forecasts load via FBDI (a server-side bulk process), so this
    // goes through the OIC integration (PDSC_PAAS_EXT/FORECAST_FBDI_INT) — a browser can't
    // build/zip an FBDI file. Here we just validate the selection, seed the dialog defaults,
    // and open the Supply Plan dialog; submitSupplyPlanChain builds the full payload + posts.
    async initiateSupplyPlan(context) {
      const { $page } = context;
      const all = $page.variables.execLinesArray || [];
      const rows = $page.functions.execSelectedRows($page.variables.gridSelection, all);

      if (!rows.length) {
        await Actions.fireNotificationEvent(context, { summary: 'Initiate Supply Plan', message: 'Select one or more lines first.', severity: 'warning', type: 'warning', displayMode: 'persist' });
        return;
      }

      // Seed defaults; Forecast Designator defaults to the current project number.
      const designator = ($page.variables.planHeader && $page.variables.planHeader.projectNumber) || '';
      $page.variables.supplyPlanForm = {
        SourceSystemCode: 'FUSION', DemandClass: '', BucketType: 'Weekly', ForecastDesignator: designator
      };

      // Lazy-load the Source System + Demand Class dropdown options (dev20 LOVs, same as old app).
      const opt = (arr, f) => {
        const seen = Object.create(null), out = [];
        (Array.isArray(arr) ? arr : []).forEach((r) => {
          const val = r[f];
          if (val == null || val === '' || seen[val]) return;
          seen[val] = 1; out.push({ value: val, label: val });
        });
        return out;
      };
      const fetchLov = async (endpoint) => {
        try {
          const r = await Actions.callRest(context, { endpoint, uriParams: { onlyData: true, limit: 500 } });
          return (r && r.body && Array.isArray(r.body.items)) ? r.body.items : [];
        } catch (e) { return []; }
      };
      const [ss, dc] = await Promise.all([
        fetchLov('dev20/getSourceSystemsLOV'),
        fetchLov('dev20/getDemandClassLOV')
      ]);
      const ssOpts = opt(ss, 'InstanceCode');
      // Guarantee FUSION is selectable even if the LOV omits/limits it.
      if (!ssOpts.some((o) => o.value === 'FUSION')) ssOpts.unshift({ value: 'FUSION', label: 'FUSION' });
      $page.variables.sourceSystemArray = ssOpts;
      $page.variables.demandClassArray = opt(dc, 'Name');

      try { await Actions.callComponentMethod(context, { selector: '#supplyPlanDialog', method: 'open' }); } catch (e) { /* best-effort */ }
    }
  }

  return SecondaryActionChain;
});
