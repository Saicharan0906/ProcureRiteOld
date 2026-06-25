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

  /** Execution Project link click: placeholder transient toast (navigation TBD). */
  class OpenExecProject extends ActionChain {
    async run(context, { event }) {
      const row = readRow(event) || {};
      const name = row.execution_project_name || '';
      await Actions.fireNotificationEvent(context, {
        summary: 'Execution Project',
        message: name ? ('Execution Project: ' + name) : 'No execution project linked to this line yet.',
        severity: 'info',
        type: 'info',
        displayMode: 'transient'
      });
    }
  }

  return OpenExecProject;
});
