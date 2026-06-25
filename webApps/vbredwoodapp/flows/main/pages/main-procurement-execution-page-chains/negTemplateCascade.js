/* Copyright (c) 2026, Oracle and/or its affiliates */
define(['vb/action/actionChain', 'vb/action/actions'], (ActionChain, Actions) => {
  'use strict';

  /**
   * Template cascade: when both Negotiation Type and Style are chosen, load the matching
   * negotiation templates (ORDS getPDSCNegotiationTemplate, keyed by P_STYLE_NAME +
   * P_NEGOTIATION_TYPE). Clears the current template pick so the user re-selects a valid one.
   */
  class NegTemplateCascade extends ActionChain {
    async run(context) {
      const { $page } = context;
      // Ignore spurious value-item-changed fires while the drawer is closed (the selects live
      // in always-rendered drawer DOM; otherwise this loops on page re-renders).
      if (!$page.variables.negDrawerOpen) return;
      const f = $page.variables.negForm || {};
      const style = f.negotiationStyle;
      const type = f.negotiationType;
      if (!style || !type) return;

      // Re-entry guard (same feedback-loop concern as the PO supplier cascade): this writes
      // negForm, which the Type/Style selects are bound to and can re-fire value-item-changed.
      // Only fetch templates once per distinct style+type combination.
      const key = style + '|' + type;
      if ($page.variables.negTemplateLoadedFor === key) return;
      $page.variables.negTemplateLoadedFor = key;

      const f2 = Object.assign({}, f, { negotiationTemplate: '' });
      $page.variables.negForm = f2;
      // Filter the templates already loaded from Fusion REST (negTemplatesAll, fetched on page
      // enter) by BU (+ global) + the chosen type + style — purely in memory, no round-trip, no ORDS.
      const bu = ($page.variables.planHeader && $page.variables.planHeader.businessUnit) || '';
      const all = $page.variables.negTemplatesAll || [];
      $page.variables.negTemplateArray = all.filter((t) =>
        (!bu || t.procurement_bu === bu || t.global_flag) &&
        t.negotiation_display_name === type && t.style_name === style);
    }
  }

  return NegTemplateCascade;
});
