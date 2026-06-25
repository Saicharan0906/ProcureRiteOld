/* Copyright (c) 2026, Oracle and/or its affiliates */
define([
  'vb/action/actionChain',
  'vb/action/actions'
], (ActionChain, Actions) => {
  'use strict';

  // -> "DD-MM-YYYY" (ORDS postPDSCPlanDetails format). String-split to avoid TZ off-by-one.
  function toDDMMYYYY(v) {
    if (!v) return null;
    const datePart = String(v).split('T')[0];
    const parts = datePart.split('-');
    if (parts.length === 3 && parts[0].length === 4) return parts[2] + '-' + parts[1] + '-' + parts[0];
    const d = new Date(v);
    if (isNaN(d.getTime())) return v;
    const p = (n) => String(n).padStart(2, '0');
    return p(d.getDate()) + '-' + p(d.getMonth() + 1) + '-' + d.getFullYear();
  }

  // Editable grid columns (two-way `{{ cell.item.data.data }}` writes straight into the row).
  const EDITABLE = [
    'item_desc', 'tag_number', 'critical_flag', 'line_type', 'planned_quantity', 'planned_cost',
    'buyer', 'supplier', 'destination_type', 'planned_start_date', 'planned_finish_date',
    'requested_delivery_date', 'status'
  ];
  const norm = (v) => String(v == null ? '' : v);

  /**
   * Save Changes — persist inline data-grid edits to ORDS. The two-way cell bindings mutate
   * the planLinesArray row objects directly; we diff them against planSnapshot (taken when
   * the grid was built) to find which lines changed, then POST postPDSCPlanDetails per line
   * (same body as savePlanLine.js). On success, reload + rebuild the grid clean.
   */
  class SavePlanGrid extends ActionChain {
    async run(context) {
      const { $application, $page } = context;
      const user = $application.variables.user || 'ProcureRite';
      const header = $page.variables.planHeader || {};

      const rows = $page.variables.planLinesArray || [];
      const snap = Object.create(null);
      ($page.variables.planSnapshot || []).forEach((r) => { if (r && r.plan_id != null) snap[r.plan_id] = r; });

      const changed = rows.filter((r) => {
        const o = r && r.plan_id != null ? snap[r.plan_id] : null;
        if (!o) return false; // brand-new rows are created via the Add/Duplicate drawer
        return EDITABLE.some((f) => norm(r[f]) !== norm(o[f]));
      });

      if (!changed.length) { await this.toast(context, 'No changes to save.', 'info'); return; }

      let ok = 0, fail = 0;
      for (const row of changed) {
        const body = {
          enable_expediting: row.enable_expediting != null ? row.enable_expediting : null,
          business_unit_name: header.businessUnit,
          project_owning_org: header.projectOrg,
          business_unit_id: header.buId != null ? header.buId : null,
          acquisition_strategy_objective: row.acquisition_strategy_objective,
          inventory_org_id: row.inventory_org_id,
          buyer: row.buyer,
          tag_number: row.tag_number,
          critical_flag: row.critical_flag,
          currency_code: row.currency_code,
          destination_type: row.destination_type,
          expenditure_type: row.expenditure_type,
          expenditure_type_id: row.expenditure_type_id,
          inv_org_name: row.inv_org_name,
          item_category: row.item_category,
          item_desc: row.item_desc,
          item_number: row.item_number,
          item_onhand: row.item_onhand,
          line_number: row.line_number,
          line_type: row.line_type,
          organization_code: row.organization_code,
          planned_cost: row.planned_cost,
          planned_finish_date: toDDMMYYYY(row.planned_finish_date),
          planned_quantity: row.planned_quantity,
          planned_start_date: toDDMMYYYY(row.planned_start_date),
          project_number: header.projectNumber || row.project_number,
          requested_delivery_date: toDDMMYYYY(row.requested_delivery_date),
          status: row.status || 'Draft',
          supplier: row.supplier,
          supplier_email_address: row.supplier_email_address,
          task_id: row.task_id,
          task_name: row.task_name,
          task_number: row.task_number,
          uom: row.uom,
          user_name: user,
          project_id: header.projectId != null ? header.projectId : row.project_id,
          plan_id: row.plan_id,
          p_plan_id: row.plan_id
        };
        try {
          const res = await Actions.callRest(context, {
            endpoint: 'PDSCBUDetails/postPDSCPlanDetails',
            body,
            headers: { 'R_PAGE_NAME': 'project-procurement-plan', 'R_USER_NAME': user }
          });
          if (res && res.ok === false) fail++; else ok++;
        } catch (e) { fail++; }
      }

      if (ok) {
        const fresh = await this.reload(context);
        $page.variables.planLinesAllArray = fresh;
        $page.variables.planLinesArray = fresh;
        $page.variables.chipDraftCount = fresh.filter((r) => r.status === 'Draft').length;
        $page.variables.chipReadyCount = fresh.filter((r) => r.status === 'Ready for Procurement').length;
        $page.variables.chipCriticalCount = fresh.filter((r) => r.critical_flag === 'Yes').length;
        try { await Actions.callChain(context, { chain: 'initPlanGrid' }); } catch (e) { /* noop */ }
      }

      if (fail && ok) await this.toast(context, ok + ' saved, ' + fail + ' failed.', 'warning');
      else if (fail) await this.toast(context, 'Failed to save ' + fail + ' line' + (fail > 1 ? 's' : '') + '.', 'error', 'persist');
      else await this.toast(context, ok + ' line' + (ok > 1 ? 's' : '') + ' saved.', 'confirmation');
    }

    // Page through ALL project lines (ORDS caps rows per request, so a single limit=5000
    // call truncates large projects). 500/page until hasMore=false; ~50k-row backstop.
    async reload(context) {
      const { $application, $page } = context;
      const user = $application.variables.user || 'ProcureRite';
      const pn = ($page.variables.planHeader && $page.variables.planHeader.projectNumber) || $page.variables.lastProjectNumber;
      if (!pn) return ($page.variables.planLinesAllArray || []);
      const all = [];
      const seen = Object.create(null);
      let offset = 0;
      for (let g = 0; g < 100; g++) {
        let body = null;
        try {
          const r = await Actions.callRest(context, {
            endpoint: 'PDSCBUDetails/getPDSCPlanDetails', uriParams: { P_PROJECT_NUMBER: pn, P_USERNAME: user, limit: 500, offset: offset }
          });
          body = r && r.body;
        } catch (e) { break; }
        const items = (body && Array.isArray(body.items)) ? body.items : [];
        let added = 0;
        for (let i = 0; i < items.length; i++) {
          const k = String(items[i].plan_id);
          if (!seen[k]) { seen[k] = 1; all.push(items[i]); added++; }
        }
        if (items.length === 0 || added === 0 || body.hasMore !== true) break;
        offset += items.length;
      }
      return all.length ? all : ($page.variables.planLinesAllArray || []);
    }

    async toast(context, message, type, displayMode) {
      await Actions.fireNotificationEvent(context, {
        summary: 'Project Procurement Plan', message: message,
        severity: type || 'confirmation', type: type || 'confirmation', displayMode: displayMode || 'transient'
      });
    }
  }

  return SavePlanGrid;
});
