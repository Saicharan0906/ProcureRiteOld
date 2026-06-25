/* Copyright (c) 2026, Oracle and/or its affiliates */
define([
  'vb/action/actionChain',
  'vb/action/actions'
], (ActionChain, Actions) => {
  'use strict';

  /** Fetch ALL rows from an ORDS GET, paging past the 25-row default until hasMore=false.
   *  De-dupes by keyField; stops if a page adds nothing new (guards an offset-ignoring handler). */
  async function fetchAll(context, endpoint, uriParams, keyField) {
    const PAGE = 500;
    const all = [];
    const seen = Object.create(null);
    let offset = 0;
    for (let guard = 0; guard < 100; guard++) {
      let body = null;
      try {
        const r = await Actions.callRest(context, { endpoint, uriParams: Object.assign({}, uriParams, { limit: PAGE, offset }) });
        body = r && r.body;
      } catch (e) { break; }
      const items = (body && Array.isArray(body.items)) ? body.items : [];
      let added = 0;
      for (let i = 0; i < items.length; i++) {
        const k = keyField ? String(items[i][keyField]) : JSON.stringify(items[i]);
        if (!seen[k]) { seen[k] = 1; all.push(items[i]); added++; }
      }
      if (items.length === 0 || added === 0 || body.hasMore !== true) break;
      offset += items.length;
    }
    return all;
  }

  /** Single REST page fetch -> items[] (empty on error). */
  async function restItems(context, endpoint, uriParams) {
    try {
      const r = await Actions.callRest(context, { endpoint, uriParams: Object.assign({ onlyData: true }, uriParams || {}) });
      const b = r && r.body;
      return (b && Array.isArray(b.items)) ? b.items : [];
    } catch (e) { return []; }
  }

  /**
   * oj-sp-smart-search filter-criterion-changed handler.
   *
   * On Project Number change the master/reference LOVs are REST-first with an ORDS fallback:
   *   - Project header : FusionFSCM/getProjects (q=ProjectNumber) -> ORDS getPDSCGetProjectByBU
   *   - Project Org LOV : dev20/getProjectOrganizationsLOV (by BusinessUnitId) -> ORDS getPDSCGetOrgbyBU
   *   - Buyer LOV       : dev20/getProcurementAgents-Buyer -> ORDS getPDSCBuyerDetails
   *   - Task LOV        : FusionFSCM/getProjectTasks (by ProjectId) -> ORDS getPDSCGetTaskByProject
   * Plan lines remain on ORDS (PDSCBUDetails/getPDSCPlanDetails, app-owned) — unchanged.
   * Other chips + keyword refine the loaded rows client-side. Re-fetch happens only when the
   * project changes. Output shapes (planHeader fields, projectOrgArray/buyerArray { value,label },
   * task row fields) are preserved exactly.
   */
  class FilterChain extends ActionChain {
    async run(context) {
      const { $application, $page } = context;
      const user = $application.variables.user || 'ProcureRite';
      const items = (r) => (r && r.body && Array.isArray(r.body.items)) ? r.body.items : [];
      const opts = (arr, field) => {
        const seen = Object.create(null);
        return arr.map((o) => ({ value: o[field], label: o[field] }))
          .filter((o) => o.value != null && o.value !== '' && !seen[o.value] && (seen[o.value] = true));
      };

      // collect applied filters + keyword
      const selected = {};
      const dateRange = {};
      let keyword = '';
      // matches a row value against a selected filter value (handles SelectSingle scalar
      // AND SelectMultiple arrays from $in)
      const matches = (rowVal, sel) => Array.isArray(sel) ? sel.indexOf(rowVal) !== -1 : rowVal === sel;
      const RANGE_FROM = { '$ge': 1, '$gte': 1 };
      const RANGE_TO = { '$le': 1, '$lte': 1 };
      const setRange = (attr, key, val) => { if (!attr) return; (dateRange[attr] = dateRange[attr] || {})[key] = val; };
      const collect = (c) => {
        if (!c) return;
        if (c.text && c.matchBy === 'phrase') { keyword = c.text; return; }
        if (Array.isArray(c.criteria)) { c.criteria.forEach(collect); return; }
        // $eq = SelectSingle, $in = SelectMultiple; both arrive flat (attribute) or nested (value{field})
        if (c.op === '$eq' || c.op === '$in') {
          if (c.attribute) { selected[c.attribute] = c.value; }
          else if (c.value && typeof c.value === 'object') {
            const k = Object.keys(c.value)[0];
            if (k) selected[k] = c.value[k];
          }
        // DateRange emits >=/<= bounds (flat attribute or nested value{field}); $between carries both.
        } else if (RANGE_FROM[c.op] || RANGE_TO[c.op]) {
          const attr = c.attribute || (c.value && typeof c.value === 'object' && Object.keys(c.value)[0]);
          const val = c.attribute ? c.value : (c.value && c.value[attr]);
          setRange(attr, RANGE_FROM[c.op] ? 'from' : 'to', val);
        } else if (c.op === '$between' && c.attribute) {
          if (Array.isArray(c.value)) { setRange(c.attribute, 'from', c.value[0]); setRange(c.attribute, 'to', c.value[1]); }
          else if (c.value && typeof c.value === 'object') { setRange(c.attribute, 'from', c.value.min || c.value.start); setRange(c.attribute, 'to', c.value.max || c.value.end); }
        }
      };
      collect($page.variables.filterCriterion);

      // Parse a date that may be ISO (YYYY-MM-DD / ...T...) or ORDS DD-MM-YYYY -> epoch ms (null if unparseable).
      const dateMs = (v) => {
        if (!v) return null;
        const s = String(v).split('T')[0];
        const p = s.split('-');
        let d;
        if (p.length === 3 && p[0].length === 4) d = new Date(+p[0], +p[1] - 1, +p[2]);
        else if (p.length === 3) d = new Date(+p[2], +p[1] - 1, +p[0]);
        else d = new Date(s);
        return isNaN(d.getTime()) ? null : d.getTime();
      };

      const pn = selected.projectNumber || '';

      if (pn !== $page.variables.lastProjectNumber) {
        if (pn) {
          // --- Project header: Fusion getProjects (q=ProjectNumber) -> ORDS getPDSCGetProjectByBU ---
          let header = {
            projectNumber: pn, projectName: '', businessUnit: '', projectOrg: '',
            startDate: '', finishDate: '', status: '', projectManager: '', projectId: null, buId: null
          };
          let headerFromFusion = false;
          try {
            const fp = await restItems(context, 'FusionFSCM/getProjects', {
              q: "ProjectNumber='" + String(pn).replace(/'/g, "''") + "'",
              fields: 'ProjectNumber,ProjectName,ProjectId,BusinessUnitId,BusinessUnitName,OwningOrganizationName,ProjectStartDate,ProjectEndDate,ProjectStatusCode,ProjectManagerName',
              limit: 1
            });
            const h = fp[0];
            if (h) {
              headerFromFusion = true;
              header = {
                projectNumber: h.ProjectNumber != null ? h.ProjectNumber : pn,
                projectName: h.ProjectName || '',
                businessUnit: h.BusinessUnitName || '',
                projectOrg: h.OwningOrganizationName || '',
                startDate: h.ProjectStartDate || '',
                finishDate: h.ProjectEndDate || '',
                status: h.ProjectStatusCode || '',
                projectManager: h.ProjectManagerName || '',
                projectId: h.ProjectId != null ? h.ProjectId : null,
                buId: h.BusinessUnitId != null ? h.BusinessUnitId : null
              };
            }
          } catch (e) { /* fall through to ORDS */ }
          if (!headerFromFusion) {
            try {
              const hdr = await Actions.callRest(context, {
                endpoint: 'PDSCBUDetails/getPDSCGetProjectByBU',
                uriParams: { P_PROJECT_NUMBER: pn, P_USERNAME: user, limit: 500 }
              });
              const h = items(hdr)[0];
              if (h) {
                header = {
                  projectNumber: h.project_number != null ? h.project_number : pn,
                  projectName: h.project_name || '',
                  businessUnit: h.bu_name || '',
                  projectOrg: h.organization_name || '',
                  startDate: h.project_start_date || '',
                  finishDate: h.project_end_date || '',
                  status: h.project_status_code || '',
                  projectManager: h.attribute1 || '',
                  projectId: h.project_id != null ? h.project_id : null,
                  buId: h.org_id != null ? h.org_id : null
                };
              }
            } catch (e) { /* header best-effort */ }
          }
          $page.variables.planHeader = header;

          // --- Project Org LOV: Fusion dev20/getProjectOrganizationsLOV (by BusinessUnitId, REST only, first 500) ---
          const orgTask = (async () => {
            if (header.buId == null) return [];
            const f = await restItems(context, 'dev20/getProjectOrganizationsLOV', {
              fields: 'OrganizationName,OrganizationId,BusinessUnitId',
              q: 'ActiveStatusFlag=true;BusinessUnitId=' + header.buId,
              limit: 500
            });
            const seen = Object.create(null);
            return f.map((o) => ({ value: o.OrganizationName, label: o.OrganizationName }))
              .filter((o) => o.value != null && o.value !== '' && !seen[o.value] && (seen[o.value] = true));
          })();

          // --- Buyer LOV: Fusion dev20/getProcurementAgents-Buyer (REST only, first 500) ---
          const buyerTask = (async () => {
            const f = await restItems(context, 'dev20/getProcurementAgents-Buyer', { limit: 500 });
            const seen = Object.create(null);
            return f.map((a) => ({ value: a.Agent, label: a.Agent }))
              .filter((o) => o.value != null && o.value !== '' && !seen[o.value] && (seen[o.value] = true));
          })();

          // --- Task LOV: Fusion getProjectTasks (by ProjectId, REST only, first 500) ---
          // Drawer cascade (taskChanged) reads task_number/task_name/task_id/task_start_date/task_end_date.
          const taskTask = (async () => {
            if (header.projectId == null) return [];
            const f = await restItems(context, 'FusionFSCM/getProjectTasks', {
              ProjectId: String(header.projectId),
              fields: 'TaskNumber,TaskName,TaskId,TaskStartDate,TaskFinishDate',
              limit: 500
            });
            return f.map((t) => ({
              task_number: t.TaskNumber,
              task_name: t.TaskName != null ? t.TaskName : '',
              task_id: t.TaskId != null ? t.TaskId : null,
              task_start_date: t.TaskStartDate != null ? t.TaskStartDate : '',
              task_end_date: t.TaskFinishDate != null ? t.TaskFinishDate : ''
            })).filter((t) => t.task_number != null && t.task_number !== '');
          })();

          // Plan lines stay on ORDS (app-owned), paged as before.
          const lineTask = fetchAll(context, 'PDSCBUDetails/getPDSCPlanDetails', { P_PROJECT_NUMBER: pn, P_USERNAME: user }, 'plan_id');

          const [orgArr, buyerArr, taskRows, lineList] = await Promise.all([orgTask, buyerTask, taskTask, lineTask]);

          $page.variables.projectOrgArray = orgArr;
          // A project has exactly one BU -> narrow the Business Unit filter to that single value.
          if (header.businessUnit) $page.variables.businessUnitArray = [{ value: header.businessUnit, label: header.businessUnit }];
          $page.variables.buyerArray = buyerArr;
          $page.variables.planLinesAllArray = lineList;
          $page.variables.taskArray = taskRows;
        } else {
          $page.variables.planHeader = {
            projectNumber: '', projectName: '', businessUnit: '', projectOrg: '',
            startDate: '', finishDate: '', status: '', projectManager: '', projectId: null
          };
          $page.variables.planLinesAllArray = [];
          $page.variables.taskArray = [];
        }
        $page.variables.lastProjectNumber = pn;
      }

      // quick-filter chip counts (computed off the full project set, like the Redwood seeded chips)
      const allRows = $page.variables.planLinesAllArray || [];
      $page.variables.chipDraftCount = allRows.filter((r) => r.status === 'Draft').length;
      $page.variables.chipReadyCount = allRows.filter((r) => r.status === 'Ready for Procurement').length;
      $page.variables.chipCriticalCount = allRows.filter((r) => r.critical_flag === 'Yes').length;

      // client-side refine of the loaded project rows
      let rows = [...allRows];
      if (selected.businessUnit != null) rows = rows.filter((r) => matches(r.business_unit, selected.businessUnit));
      if (selected.itemCategory != null) rows = rows.filter((r) => matches(r.item_category, selected.itemCategory));
      if (selected.buyer != null) rows = rows.filter((r) => matches(r.buyer, selected.buyer));
      if (selected.status != null) rows = rows.filter((r) => matches(r.status, selected.status));
      if (selected.critical != null) rows = rows.filter((r) => matches(r.critical_flag, selected.critical));
      // Requested Delivery Date range (only narrows when the user applies the date filter).
      const dr = dateRange.requested_delivery_date;
      if (dr && (dr.from || dr.to)) {
        const from = dateMs(dr.from);
        const to = dateMs(dr.to);
        rows = rows.filter((r) => {
          const t = dateMs(r.requested_delivery_date);
          if (t == null) return false;
          if (from != null && t < from) return false;
          if (to != null && t > to) return false;
          return true;
        });
      }
      if (keyword) {
        const words = String(keyword).toLowerCase().split(/\s+/).filter(Boolean);
        const KW = ['item_number', 'item_desc', 'task_name', 'supplier'];
        rows = rows.filter((item) => words.some((w) => KW.some((f) => item[f] && String(item[f]).toLowerCase().includes(w))));
      }

      // active quick-filter chip (applied on top of the smart-search filters)
      const chip = $page.variables.activeQuickChipId;
      if (chip === 'draft') rows = rows.filter((r) => r.status === 'Draft');
      else if (chip === 'ready') rows = rows.filter((r) => r.status === 'Ready for Procurement');
      else if (chip === 'critical') rows = rows.filter((r) => r.critical_flag === 'Yes');

      $page.variables.planLinesArray = rows;

      // planLinesArray was reassigned (new reference) — rebuild the BufferingDataProvider +
      // RowDataGridProvider so the editable data-grid reflects the freshly filtered rows.
      try { await Actions.callChain(context, { chain: 'initPlanGrid' }); } catch (e) { /* grid best-effort */ }

      // Pre-load the drawer LOVs (Supplier / Currency / Expenditure Type / Inventory Org) once a
      // project is selected so the INLINE grid dropdowns (and the drawer) are populated — matches
      // the old app where these grid cells were dropdowns. Cached per project, so it's a one-off.
      try { await Actions.callChain(context, { chain: 'loadDrawerLovs' }); } catch (e) { /* LOVs best-effort */ }
    }
  }

  return FilterChain;
});
