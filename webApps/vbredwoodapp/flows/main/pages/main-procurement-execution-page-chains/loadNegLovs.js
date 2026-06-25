/* Copyright (c) 2026, Oracle and/or its affiliates */
define(['vb/action/actionChain', 'vb/action/actions'], (ActionChain, Actions) => {
  'use strict';

  /**
   * Load the Negotiation drawer header LOVs (100% direct Fusion REST, no ORDS):
   *  - Type + Style -> derived IN-MEMORY from negTemplatesAll (Fusion supplierNegotiationTemplates,
   *    fetched on page enter), SCOPED to the project's BU (+ global templates) so the user only sees
   *    combinations valid for that BU -> CreateNegotiationFromTemplate succeeds.
   *  - Currency -> Fusion currenciesLOV ; Buyer -> Fusion procurementAgents.
   * Template depends on Type + Style and is filtered in negTemplateCascade. Cached per BU.
   */
  class LoadNegLovs extends ActionChain {
    async run(context) {
      const { $page } = context;
      const bu = ($page.variables.planHeader && $page.variables.planHeader.businessUnit) || '';
      const items = (r) => (r && r.body && Array.isArray(r.body.items)) ? r.body.items : [];

      // Always re-derive Type/Style for the current BU from the in-memory templates (instant).
      const all = $page.variables.negTemplatesAll || [];
      const forBu = all.filter((t) => !bu || t.procurement_bu === bu || t.global_flag);
      const dseen = Object.create(null), sseen = Object.create(null);
      $page.variables.negTypeArray = forBu.filter((t) => !dseen[t.negotiation_display_name] && (dseen[t.negotiation_display_name] = 1))
        .map((t) => ({ negotiation_display_name: t.negotiation_display_name, negotiation_type_id: t.negotiation_type_id }));
      $page.variables.negStyleArray = forBu.filter((t) => !sseen[t.style_name] && (sseen[t.style_name] = 1))
        .map((t) => ({ style_name: t.style_name }));

      // Currency + Buyer are BU-scoped -> (re)load per BU via direct Fusion REST.
      if ($page.variables.negLovsLoadedFor === bu && ($page.variables.negCurrencyArray || []).length) return;
      const [cur, buyer] = await Promise.allSettled([
        Actions.callRest(context, { endpoint: 'FusionFSCM/getCurrencies', uriParams: { limit: 300, onlyData: true, fields: 'CurrencyCode,Name' } }),
        Actions.callRest(context, { endpoint: 'FusionFSCM/getProcurementAgents', uriParams: { limit: 500, onlyData: true, fields: 'AgentId,Agent' } })
      ]);
      if (cur.status === 'fulfilled') $page.variables.negCurrencyArray = items(cur.value);
      if (buyer.status === 'fulfilled') $page.variables.negBuyerArray = items(buyer.value);
      $page.variables.negLovsLoadedFor = bu;
    }
  }

  return LoadNegLovs;
});
