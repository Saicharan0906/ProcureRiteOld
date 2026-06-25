/* Copyright (c) 2026, Oracle and/or its affiliates */
define([
  'vb/action/actionChain',
  'vb/action/actions'
], (ActionChain, Actions) => {
  'use strict';

  // -> "DD-MM-YYYY". String-split YYYY-MM-DD / ISO (no Date object — avoids the
  //    timezone off-by-one the old app's convertDateFormat also avoids); fall back to Date.
  function toDDMMYYYY(v) {
    if (!v) return null;
    const datePart = String(v).split('T')[0];
    const parts = datePart.split('-');
    if (parts.length === 3 && parts[0].length === 4) {
      return parts[2] + '-' + parts[1] + '-' + parts[0];
    }
    const d = new Date(v);
    if (isNaN(d.getTime())) return v;
    const p = (n) => String(n).padStart(2, '0');
    return p(d.getDate()) + '-' + p(d.getMonth() + 1) + '-' + d.getFullYear();
  }

  /**
   * Save the drawer's plan line via postPDSCPlanDetails (one endpoint for INSERT & UPDATE).
   * Body mirrors the old working saveplanDialog payload. Feedback uses fireNotificationEvent
   * (the shell-rendered notification the old app uses) — spShowToast was not surfacing.
   */
  class SavePlanLine extends ActionChain {
    async run(context) {
      const { $application, $page } = context;
      const user = $application.variables.user || 'ProcureRite';
      const f = $page.variables.planForm || {};
      const h = $page.variables.planHeader || {};

      if (!f.item_number) {
        await this.notify(context, 'Validation', 'Item Number is required.', 'warning');
        return;
      }
      $page.variables.drawerSaving = true;

      const body = {
        enable_expediting: f.enable_expediting != null ? f.enable_expediting : null,
        business_unit_name: h.businessUnit,
        project_owning_org: h.projectOrg,
        business_unit_id: h.buId != null ? h.buId : null,
        acquisition_strategy_objective: f.acquisition_strategy_objective,
        inventory_org_id: f.inventory_org_id,
        buyer: f.buyer,
        tag_number: f.tag_number,
        critical_flag: f.critical_flag,
        currency_code: f.currency_code,
        destination_type: f.destination_type,
        expenditure_type: f.expenditure_type,
        expenditure_type_id: f.expenditure_type_id,
        inv_org_name: f.inv_org_name,
        item_category: f.item_category,
        item_desc: f.item_desc,
        item_number: f.item_number,
        item_onhand: f.item_onhand,
        line_number: f.line_number,
        line_type: f.line_type,
        organization_code: f.organization_code,
        planned_cost: f.planned_cost,
        planned_finish_date: toDDMMYYYY(f.planned_finish_date),
        planned_quantity: f.planned_quantity,
        planned_start_date: toDDMMYYYY(f.planned_start_date),
        project_number: h.projectNumber,
        requested_delivery_date: toDDMMYYYY(f.requested_delivery_date),
        status: f.status || 'Draft',
        supplier: f.supplier,
        supplier_email_address: f.supplier_email_address,
        task_id: f.task_id,
        task_name: f.task_name,
        task_number: f.task_number,
        uom: f.uom,
        user_name: user,
        project_id: h.projectId
      };
      if ($page.variables.drawerMode === 'edit' && f.plan_id != null) {
        body.plan_id = f.plan_id;
        body.p_plan_id = f.plan_id;
      } else {
        body.isNew = 'Y';
      }

      try {
        const res = await Actions.callRest(context, {
          endpoint: 'PDSCBUDetails/postPDSCPlanDetails',
          body,
          headers: { 'R_PAGE_NAME': 'project-procurement-plan', 'R_USER_NAME': user }
        });
        if (res && res.ok === false) {
          const msg = (res.body && (res.body.detail || res.body.message)) || ('Save failed (HTTP ' + res.status + ')');
          throw new Error(typeof msg === 'string' ? msg : JSON.stringify(msg));
        }
      } catch (e) {
        $page.variables.drawerSaving = false;
        await this.notify(context, 'Save failed', (e && e.message) || 'Unknown error saving the plan line.', 'error', 'persist');
        return;
      }

      $page.variables.drawerSaving = false;

      // Re-read the project's lines. The ORDS getPDSCPlanDetails handler is user/project
      // scoped (requires P_USERNAME) and may not return lines for a project the placeholder
      // user isn't associated with - so if the just-saved row isn't in the reload, merge it
      // in optimistically so the grid shows it immediately.
      const editing = $page.variables.drawerMode === 'edit';
      const savedRow = {
        plan_id: (f.plan_id != null ? f.plan_id : ('tmp-' + Date.now())),
        line_number: f.line_number, critical_flag: f.critical_flag, line_type: f.line_type,
        item_number: f.item_number, item_desc: f.item_desc, item_category: f.item_category,
        task_number: f.task_number, task_name: f.task_name, planned_quantity: f.planned_quantity,
        uom: f.uom, planned_cost: f.planned_cost, currency_code: f.currency_code,
        buyer: f.buyer, supplier: f.supplier, status: f.status || 'Draft', business_unit: h.businessUnit
      };
      let rows = await this.reload(context);
      const present = rows.some((r) => (f.plan_id != null && String(r.plan_id) === String(f.plan_id))
        || (r.item_number === savedRow.item_number && String(r.line_number) === String(savedRow.line_number)));
      if (!present) rows = [savedRow].concat(rows);
      $page.variables.planLinesAllArray = rows;
      $page.variables.planLinesArray = rows;
      $page.variables.chipDraftCount = rows.filter((r) => r.status === 'Draft').length;
      $page.variables.chipReadyCount = rows.filter((r) => r.status === 'Ready for Procurement').length;
      $page.variables.chipCriticalCount = rows.filter((r) => r.critical_flag === 'Yes').length;

      // planLinesArray got a new reference — rebuild the data-grid provider (BufferingDataProvider
      // + RowDataGridProvider) so the editable grid actually shows the just-saved line. Without
      // this the grid keeps its stale provider and the new row never appears.
      try { await Actions.callChain(context, { chain: 'initPlanGrid' }); } catch (e) { /* grid best-effort */ }

      $page.variables.drawerOpen = false;
      await this.notify(context, 'Saved', editing ? 'Plan line updated.' : 'Plan line added.', 'confirmation');
    }

    // Page through ALL project lines (ORDS caps rows/request; single limit=5000 truncates).
    async reload(context) {
      const { $application, $page } = context;
      const user = $application.variables.user || 'ProcureRite';
      const pn = ($page.variables.planHeader && $page.variables.planHeader.projectNumber) || $page.variables.lastProjectNumber;
      if (!pn) return [];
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
      return all;
    }

    async notify(context, summary, message, type, displayMode) {
      await Actions.fireNotificationEvent(context, {
        summary: summary,
        message: message,
        severity: type,
        type: type,
        displayMode: displayMode || 'transient'
      });
    }
  }

  return SavePlanLine;
});
