/* Copyright (c) 2026, Oracle and/or its affiliates */
define([
  'vb/action/actionChain',
  'vb/action/actions'
], (ActionChain, Actions) => {
  'use strict';

  /**
   * Page enter: set active nav tab, load Business Unit list (ORDS PDSCBUDetails/getPDSCBUDetails)
   * and the four dev20 LOVs (line types, group type / PON_GROUP_TYPE generic lookups,
   * price-break type / PON_PRICE_BREAK_TYPE, project templates).
   */
  class VbEnterChain extends ActionChain {
    async run(context) {
      const { $application, $page } = context;
      $application.variables.activeNavTab = 'main-admin';

      const dedupe = (arr, field) => {
        const seen = Object.create(null);
        return (arr || [])
          .map((o) => ({ value: o[field], label: o[field] }))
          .filter((o) => o.value != null && o.value !== '' && !seen[o.value] && (seen[o.value] = true));
      };

      const [bu, lineTypes, groupType, priceBreak, projTemplates] = await Promise.allSettled([
        Actions.callRest(context, { endpoint: 'PDSCBUDetails/getPDSCBUDetails' }),
        Actions.callRest(context, { endpoint: 'dev20/getLineTypes', uriParams: { fields: 'LineType,LineTypeCode,LineTypeId' } }),
        Actions.callRest(context, { endpoint: 'dev20/getGenericLookups' }),
        Actions.callRest(context, { endpoint: 'dev20/getPriceBreakType' }),
        Actions.callRest(context, { endpoint: 'dev20/getProjectTemplatesLOV2', uriParams: { limit: '110' } })
      ]);

      if (bu.status === 'fulfilled' && bu.value && bu.value.body) {
        $page.variables.businessUnitArray = dedupe(bu.value.body.items, 'bu_name');
      }
      if (lineTypes.status === 'fulfilled' && lineTypes.value && lineTypes.value.body) {
        $page.variables.lineTypesArray = lineTypes.value.body.items || [];
      }
      if (groupType.status === 'fulfilled' && groupType.value && groupType.value.body) {
        const items = groupType.value.body.items || [];
        $page.variables.groupTypeArray = (items[0] && items[0].lookupCodes) ? items[0].lookupCodes : [];
      }
      if (priceBreak.status === 'fulfilled' && priceBreak.value && priceBreak.value.body) {
        const items = priceBreak.value.body.items || [];
        $page.variables.priceBreakTypeArray = (items[0] && items[0].lookupCodes) ? items[0].lookupCodes : [];
      }
      if (projTemplates.status === 'fulfilled' && projTemplates.value && projTemplates.value.body) {
        $page.variables.projectTemplatesArray = projTemplates.value.body.items || [];
      }
    }
  }

  return VbEnterChain;
});
