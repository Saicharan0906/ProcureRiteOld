/* Copyright (c) 2026, Oracle and/or its affiliates */
define([
  'vb/action/actionChain',
  'vb/action/actions'
], (ActionChain, Actions) => {
  'use strict';

  // Read the clicked row off the nearest ancestor (across the composed path) carrying
  // data-row. For an oj-button the data-row is on the host; the native click target is
  // inside its shadow DOM, so we must use composedPath()/the ojAction target.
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

  /** Open the Communication History drawer: load the log for the clicked line (ORDS
   *  getPDSCCommunicationLog, P_EXPEDITE_WORKBENCH_ID), then open the drawer. */
  class OpenComms extends ActionChain {
    async run(context, { event }) {
      const { $page } = context;
      const row = readRow(event) || {};
      $page.variables.commsRow = row;            // remember for Add Note reload
      $page.variables.commNote = '';
      let items = [];
      try {
        const r = await Actions.callRest(context, {
          endpoint: 'PDSCBUDetails/getPDSCCommunicationLog',
          uriParams: { P_EXPEDITE_WORKBENCH_ID: row.expedite_workbench_id }
        });
        items = (r && r.body && Array.isArray(r.body.items)) ? r.body.items : [];
      } catch (e) { items = []; }
      $page.variables.commsArray = items;
      $page.variables.commsDrawerOpen = true;
    }
  }

  return OpenComms;
});
