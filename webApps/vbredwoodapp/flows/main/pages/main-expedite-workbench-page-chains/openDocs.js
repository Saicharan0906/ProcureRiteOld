/* Copyright (c) 2026, Oracle and/or its affiliates */
define([
  'vb/action/actionChain',
  'vb/action/actions'
], (ActionChain, Actions) => {
  'use strict';

  function readRow(event) {
    if (!event) return null;
    const candidates = [];
    try { if (typeof event.composedPath === 'function') candidates.push.apply(candidates, event.composedPath()); } catch (e) { /* noop */ }
    if (event.target) candidates.push(event.target);
    if (event.currentTarget) candidates.push(event.currentTarget);
    const orig = event.detail && event.detail.originalEvent;
    if (orig) {
      try { if (typeof orig.composedPath === 'function') candidates.push.apply(candidates, orig.composedPath()); } catch (e) { /* noop */ }
      if (orig.target) candidates.push(orig.target);
    }
    for (let i = 0; i < candidates.length; i++) {
      let node = candidates[i];
      while (node && node.getAttribute) {
        const json = node.getAttribute('data-row');
        if (json) { try { return JSON.parse(json); } catch (e) { return null; } }
        node = node.parentElement;
      }
    }
    return null;
  }

  /** Open the Documents drawer: load the documents for the clicked line (ORDS
   *  getPDSCExpediteDocuments, expedite_workbench_id), then open the drawer. */
  class OpenDocs extends ActionChain {
    async run(context, { event }) {
      const { $page } = context;
      const row = readRow(event) || {};
      let items = [];
      try {
        const r = await Actions.callRest(context, {
          endpoint: 'PDSCBUDetails/getPDSCExpediteDocuments',
          uriParams: { expedite_workbench_id: row.expedite_workbench_id }
        });
        items = (r && r.body && Array.isArray(r.body.items)) ? r.body.items : [];
      } catch (e) { items = []; }
      $page.variables.docsArray = items;
      $page.variables.docsDrawerOpen = true;
    }
  }

  return OpenDocs;
});
