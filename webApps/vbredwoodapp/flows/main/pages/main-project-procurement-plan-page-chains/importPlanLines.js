/* Copyright (c) 2026, Oracle and/or its affiliates */
define([
  'vb/action/actionChain',
  'vb/action/actions'
], (ActionChain, Actions) => {
  'use strict';

  function num(v) { if (v == null || v === '') return null; const n = Number(v); return isNaN(n) ? null : n; }

  // -> "DD-MM-YYYY" (postPDSCPlanDetails expects this; mirrors savePlanLine.toDDMMYYYY).
  function toDDMMYYYY(v) {
    if (!v) return null;
    const parts = String(v).split('T')[0].split('-');
    if (parts.length === 3 && parts[0].length === 4) return parts[2] + '-' + parts[1] + '-' + parts[0];
    const d = new Date(v);
    if (isNaN(d.getTime())) return v;
    const p = (n) => String(n).padStart(2, '0');
    return p(d.getDate()) + '-' + p(d.getMonth() + 1) + '-' + d.getFullYear();
  }

  /**
   * Import plan lines from a CSV file (Excel-compatible; symmetric with Export). Opens a file
   * dialog via $page.functions.pickCsvRows, builds a postPDSCPlanDetails body per row using the
   * selected project's header context, POSTs each (INSERT), then reloads + rebuilds the grid.
   * CSV header may use the export labels (Item Number, Planned Qty, …) or field names.
   */
  class ImportPlanLines extends ActionChain {
    async run(context) {
      const { $application, $page } = context;
      const user = $application.variables.user || 'ProcureRite';
      const h = $page.variables.planHeader || {};

      if (!h.projectNumber) {
        await this.notify(context, 'Import', 'Select a Project first, then import its lines.', 'warning');
        return;
      }

      let rows = [];
      try { rows = await $page.functions.pickCsvRows(); } catch (e) { rows = []; }
      if (!rows || !rows.length) return; // cancelled / empty file

      // Derive Planned Start/Finish (+ Task Id) from the project's tasks by task number — same as
      // the drawer's task cascade — so imported lines get dates even when the CSV omits them.
      const taskMap = await this.taskDateMap(context);

      const baseNum = ($page.variables.planLinesAllArray || []).reduce((m, l) => Math.max(m, Number(l.line_number) || 0), 0);
      let ok = 0, skipped = 0, failed = 0;

      for (let i = 0; i < rows.length; i++) {
        const r = rows[i];
        if (!r.item_number) { skipped++; continue; }
        const td = taskMap[String(r.task_number || '')] || {};
        const body = {
          business_unit_name: h.businessUnit, project_owning_org: h.projectOrg,
          business_unit_id: h.buId != null ? h.buId : null, project_number: h.projectNumber,
          project_id: h.projectId != null ? h.projectId : null, user_name: user, isNew: 'Y',
          status: r.status || 'Draft',
          line_number: num(r.line_number) != null ? num(r.line_number) : (baseNum + i + 1),
          critical_flag: r.critical_flag || 'No', line_type: r.line_type || 'Goods',
          item_number: r.item_number, item_desc: r.item_desc || '', item_category: r.item_category || '',
          task_number: r.task_number || '', task_name: r.task_name || (td.name || ''), task_id: td.id != null ? td.id : null,
          planned_quantity: num(r.planned_quantity), planned_cost: num(r.planned_cost),
          uom: r.uom || '', currency_code: r.currency_code || 'USD',
          buyer: r.buyer || '', supplier: r.supplier || '',
          destination_type: r.destination_type || 'Expense', tag_number: r.tag_number || '',
          planned_start_date: r.planned_start_date ? toDDMMYYYY(r.planned_start_date) : (td.start ? toDDMMYYYY(td.start) : null),
          planned_finish_date: r.planned_finish_date ? toDDMMYYYY(r.planned_finish_date) : (td.finish ? toDDMMYYYY(td.finish) : null),
          requested_delivery_date: r.requested_delivery_date ? toDDMMYYYY(r.requested_delivery_date) : null
        };
        try {
          const res = await Actions.callRest(context, {
            endpoint: 'PDSCBUDetails/postPDSCPlanDetails', body,
            headers: { 'R_PAGE_NAME': 'project-procurement-plan', 'R_USER_NAME': user }
          });
          if (res && res.ok === false) failed++; else ok++;
        } catch (e) { failed++; }
      }

      // Reload the project's lines (paged) + rebuild the data-grid so imports show immediately.
      const fresh = await this.reload(context);
      $page.variables.planLinesAllArray = fresh;
      $page.variables.planLinesArray = fresh;
      try { await Actions.callChain(context, { chain: 'initPlanGrid' }); } catch (e) { /* grid best-effort */ }

      const extra = (skipped ? (', ' + skipped + ' skipped (no item)') : '') + (failed ? (', ' + failed + ' failed') : '');
      await this.notify(context, 'Import', 'Imported ' + ok + ' line(s)' + extra + '.', ok ? 'confirmation' : 'warning');
    }

    // Map task_number -> { id, name, start, finish } from the project's Fusion tasks.
    async taskDateMap(context) {
      const { $page } = context;
      const h = $page.variables.planHeader || {};
      const map = Object.create(null);
      if (h.projectId == null) return map;
      try {
        const r = await Actions.callRest(context, {
          endpoint: 'FusionFSCM/getProjectTasks',
          uriParams: { ProjectId: String(h.projectId), fields: 'TaskNumber,TaskName,TaskId,TaskStartDate,TaskFinishDate', onlyData: true, limit: 500 }
        });
        const items = (r && r.body && Array.isArray(r.body.items)) ? r.body.items : [];
        items.forEach((t) => {
          if (t.TaskNumber != null) map[String(t.TaskNumber)] = { id: t.TaskId != null ? t.TaskId : null, name: t.TaskName || '', start: t.TaskStartDate || '', finish: t.TaskFinishDate || '' };
        });
      } catch (e) { /* best-effort */ }
      return map;
    }

    async reload(context) {
      const { $application, $page } = context;
      const user = $application.variables.user || 'ProcureRite';
      const pn = ($page.variables.planHeader && $page.variables.planHeader.projectNumber) || $page.variables.lastProjectNumber;
      if (!pn) return [];
      const all = []; const seen = Object.create(null); let offset = 0;
      for (let g = 0; g < 100; g++) {
        let body = null;
        try {
          const rr = await Actions.callRest(context, { endpoint: 'PDSCBUDetails/getPDSCPlanDetails', uriParams: { P_PROJECT_NUMBER: pn, P_USERNAME: user, limit: 500, offset: offset } });
          body = rr && rr.body;
        } catch (e) { break; }
        const items = (body && Array.isArray(body.items)) ? body.items : [];
        let added = 0;
        for (let i = 0; i < items.length; i++) { const k = String(items[i].plan_id); if (!seen[k]) { seen[k] = 1; all.push(items[i]); added++; } }
        if (items.length === 0 || added === 0 || body.hasMore !== true) break;
        offset += items.length;
      }
      return all;
    }

    async notify(context, summary, message, type) {
      await Actions.fireNotificationEvent(context, { summary: summary, message: message, severity: type, type: type, displayMode: type === 'warning' ? 'persist' : 'transient' });
    }
  }

  return ImportPlanLines;
});
