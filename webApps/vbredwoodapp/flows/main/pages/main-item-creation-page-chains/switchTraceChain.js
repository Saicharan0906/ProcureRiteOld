/* Copyright (c) 2026, Oracle and/or its affiliates */
define(['vb/action/actionChain'], (ActionChain) => {
  'use strict';

  /**
   * Enable Trace switch (ported from the original SwitchValueChangeChain). The original
   * called the app-level application:EnableTraceId chain to generate a trace id. That chain
   * (and $application.variables.traceIdDisplay) does not yet exist in the Rework app, so we
   * only record the toggle on the page. The Create flow already passes
   * $application.variables.traceIdDisplay || null in its R_TRACE_ID header, so this stays
   * forward-compatible once the app-level trace plumbing is added.
   */
  class SwitchTraceChain extends ActionChain {
    async run(context, { value }) {
      const { $page } = context;
      $page.variables.enableTrace = !!value;
    }
  }

  return SwitchTraceChain;
});
