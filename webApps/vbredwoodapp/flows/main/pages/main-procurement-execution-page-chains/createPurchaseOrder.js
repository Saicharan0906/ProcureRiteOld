/* Copyright (c) 2026, Oracle and/or its affiliates */
define(['vb/action/actionChain', 'vb/action/actions'], (ActionChain, Actions) => {
  'use strict';

  function num(v) { const n = Number(v); return isNaN(n) ? 0 : n; }
  // Coerce an app-maintenance flag (boolean, 'Y'/'N', 'true'/'false', 1/0, or null) to a real
  // boolean. draftPurchaseOrders REQUIRES concrete booleans (e.g. PayOnReceiptFlag) — a null/
  // undefined value 400s ("You must provide a value for the PayOnReceiptFlag attribute").
  function bool(v) { return v === true || v === 'Y' || v === 'y' || v === 'true' || v === 1 || v === '1'; }

  /**
   * Create a draft Purchase Order for the staged lines via direct Fusion REST
   * (FusionFSCM/createPurchaseOrder -> /draftPurchaseOrders). Payload mirrors the old app's
   * constructPodata: header (ProcurementBU / Buyer / Supplier / Site / Currency / BillTo +
   * app-maintenance flags) and one line per row, each with a schedule (ship-to + tolerances)
   * and a project DFF distribution (__FLEX_Context PO_Purchase_Order). On success it syncs each
   * line back to PDSC (postPDSCGetPODetailsForExec) and optimistically stamps the grid rows
   * with the new PO number + 'PO Created' status.
   */
  class CreatePurchaseOrder extends ActionChain {
    async run(context) {
      const { $application, $page } = context;
      const user = $application.variables.user || 'ProcureRite';
      const h = $page.variables.planHeader || {};
      const f = $page.variables.poForm || {};
      const lines = $page.variables.poLinesArray || [];
      const PAGE = 'procurement-execution';

      if (!lines.length) { await this.notify(context, 'Purchase Order', 'No lines to order.', 'warning'); return; }
      // ProcurementBU must be a single, exact BU name — an empty value matches every BU and Fusion
      // 400s ("LOV_ProcurementBU ... leads to multiple matching rows"). The project header BU can be
      // blank for cache-seeded projects, so fall back to the line's own business_unit_name.
      const firstLine = lines[0] || {};
      const bu = h.businessUnit || firstLine.business_unit_name || firstLine.business_unit || '';
      if (!bu) { await this.notify(context, 'Validation', 'Could not determine the Procurement BU for these lines.', 'warning'); return; }
      if (!f.supplier) { await this.notify(context, 'Validation', 'Select a Supplier.', 'warning'); return; }
      if (!f.supplierSite) { await this.notify(context, 'Validation', 'Select a Supplier Site.', 'warning'); return; }
      if (!f.buyer) { await this.notify(context, 'Validation', 'Select a Buyer.', 'warning'); return; }
      if (!f.currencyCode) { await this.notify(context, 'Validation', 'Select a Currency.', 'warning'); return; }
      if (lines.some((l) => !(num(l.order_quantity) > 0))) {
        await this.notify(context, 'Validation', 'Each line needs a positive Order Qty.', 'warning'); return;
      }

      $page.variables.poSaving = true;
      let failed = 'createPurchaseOrder';

      try {
        // App-maintenance defaults (best-effort): tolerances, matching, routing, comm method, flags.
        let am = {};
        try {
          const r = await Actions.callRest(context, { endpoint: 'PDSCBUDetails/getPDSCAppMaintenance', uriParams: { business_unit: bu, P_USERNAME: user } });
          am = (r && r.body && Array.isArray(r.body.items) && r.body.items[0]) ? r.body.items[0] : {};
        } catch (e) { /* defaults stand */ }

        // Fallback delivery date (~1 month out) when a line has none — draftPurchaseOrders needs a date.
        const futureDate = (function () { const d = new Date(); d.setMonth(d.getMonth() + 1); return d.toISOString().slice(0, 10); })();

        const poLines = lines.map((l, idx) => {
          const n = idx + 1;
          const delivDate = l.requested_delivery_date || futureDate;
          const destType = l.destination_type || 'Inventory';
          // Ship-to / deliver-to: the line's inventory org is null for Expense lines and cache-seeded
          // projects, so fall back to the (user-picked) Bill-To location — a valid org/location for the
          // BU. Verified live on dev20 for an Expense line (PO US165336) and an Inventory line (US165335).
          const shipTo = l.inv_org_name || f.billToLocation || '';
          const dist = {
            DistributionNumber: n,
            DeliverToLocation: shipTo,
            Quantity: num(l.order_quantity)
          };
          // Project distribution DFF only when the FULL set is present (project + task + expenditure
          // type). Cache-seeded / Expense lines lack task/expenditure ids; sending a partial DFF errors,
          // so we omit it and create a (still valid) standalone PO.
          if (h.projectId != null && l.task_id != null && l.expenditure_type_id != null) {
            dist.projectDFF = [{
              _PROJECT_ID: h.projectId,
              __FLEX_Context: 'PO_Purchase_Order',
              _ORGANIZATION_ID: (h.orgId != null ? h.orgId : null),
              _TASK_ID: l.task_id,
              _EXPENDITURE_ITEM_DATE: delivDate,
              _EXPENDITURE_TYPE_ID: l.expenditure_type_id
            }];
          }
          return {
            LineNumber: n,
            LineType: l.line_type || 'Goods',
            Item: l.item_number,
            Category: l.item_category,
            Description: l.item_desc,
            Quantity: num(l.order_quantity),
            Price: num(l.po_price_entered),
            UOM: l.uom,
            schedules: [{
              ScheduleNumber: n,
              Quantity: num(l.order_quantity),
              ShipToLocation: shipTo,
              ShipToOrganization: shipTo,
              // Defaults proven live on dev20 (PO US165335 inventory / US165336 expense) for when
              // app-maintenance has no row. Receipt required defaults by destination (Inventory yes / Expense no).
              ReceiptCloseTolerancePercent: num(am.receipt_close_tolerance_percent),
              InvoiceMatchOptionCode: am.invoice_match_option_code || 'R',
              RequestedShipDate: delivDate,
              RequestedDeliveryDate: delivDate,
              InvoiceCloseTolerancePercent: num(am.invoice_close_tolerance_percent),
              InspectionRequiredFlag: bool(am.inspection_required),
              ReceiptRequiredFlag: (am.receipt_required != null ? bool(am.receipt_required) : (destType === 'Inventory')),
              ReceiptRoutingId: (am.receipt_routing_id != null ? am.receipt_routing_id : 3),
              DestinationType: destType,
              distributions: [dist]
            }]
          };
        });

        const body = {
          ProcurementBU: bu,
          RequisitioningBU: bu,
          Buyer: f.buyer,
          Supplier: f.supplier,
          CurrencyCode: f.currencyCode,
          SupplierSite: f.supplierSite,
          BillToLocation: f.billToLocation,
          RequiredAcknowledgment: am.required_acknowledgment || 'None',
          SupplierCommunicationMethod: am.supplier_communication_method || 'EMAIL',
          SupplierEmailAddress: f.supplierEmailAddress,
          BuyerManagedTransportFlag: bool(am.buyer_managed_transport),
          PayOnReceiptFlag: bool(am.pay_on_receipt),
          PaymentTerms: am.payment_terms || 'Net 30',
          lines: poLines
        };

        const res = await Actions.callRest(context, { endpoint: 'FusionFSCM/createPurchaseOrder', body });
        if (!res || res.ok === false) {
          const b = res && res.body;
          const msg = (b && (b.detail || b.message))
            || (b && b['o:errorDetails'] && b['o:errorDetails'][0] && b['o:errorDetails'][0].detail)
            || (typeof b === 'string' ? b : null)
            || ('Purchase Order create failed (HTTP ' + (res ? res.status : '?') + ')');
          throw new Error(typeof msg === 'string' ? msg : JSON.stringify(msg));
        }

        const poNum = res.body && res.body.OrderNumber;
        const poHdrId = res.body && res.body.POHeaderId;
        const poStatus = (res.body && res.body.Status) || 'PO Created';
        const respLines = (res.body && res.body.lines && Array.isArray(res.body.lines.items)) ? res.body.lines.items
          : (res.body && Array.isArray(res.body.lines) ? res.body.lines : []);

        // Sync each line back to PDSC (best-effort).
        failed = 'postPDSCGetPODetailsForExec';
        for (let i = 0; i < lines.length; i++) {
          const l = lines[i];
          const lineId = respLines[i] ? respLines[i].POLineId : null;
          const syncBody = {
            // PO_ID MUST be null here: pdsc_populate_po_details only INSERTs when
            // "P_PO_ID IS NULL OR P_REQUISITION_NUMBER IS NOT NULL". For a direct PO (no prior
            // requisition) sending PO_ID skipped the insert silently -> the PO link never saved and
            // vanished on reload (PR-094). PO_ID isn't stored anyway (the row uses pdsc_po_id_seq);
            // the real Oracle header id is carried in ORACLE_PO_HEADER_ID below.
            PO_NUMBER: poNum, PO_ID: null, req_id: null,
            execute_id: l.execute_id, plan_id: l.plan_id,
            po_price_entered: num(l.po_price_entered), requisition_number: l.requisition_number,
            item_number: l.item_number, supplier: f.supplier, supplier_site: f.supplierSite,
            quantity: num(l.order_quantity), need_by_date: null,
            ORACLE_PO_HEADER_ID: poHdrId, ORACLE_PO_LINE_ID: lineId, error_details: null,
            status: poStatus, project_number: l.project_number || h.projectNumber,
            planned_qty: l.planned_quantity, total_ordered_quantity: l.total_ordered_quantity, remaining_qty: l.remaining_quantity
          };
          try {
            await Actions.callRest(context, {
              endpoint: 'PDSCBUDetails/postPDSCGetPODetailsForExec',
              body: syncBody,
              headers: { 'R_PAGE_NAME': PAGE, 'R_TRACE_ID': $application.variables.traceIdDisplay || null, 'R_USER_NAME': user }
            });
          } catch (e) { /* best-effort sync */ }
        }

        // Write-through persist the Oracle PO line detail into RITE_PDSC_ORACLE_PO_DETAILS so the
        // Cost Tracker + Oracle PO view (which join that table) show this PO immediately — durable
        // DB persistence, NOT the removed OIC cache. Best-effort: never block PO-create success.
        failed = 'persistOraclePoDetails';
        try { await this.persistOraclePoDetails(context, poNum, lines, h, user); } catch (e) { /* best-effort */ }

        // Optimistic grid update. Stamp the PO number + the ordered/total/remaining quantities onto
        // the matching lines so they show immediately. Do NOT touch Status — it stays the line
        // lifecycle ('Ready for Procurement'), same as the old app (PR-065). Quantity by execute_id.
        const orderedBy = Object.create(null);
        lines.forEach((l) => { orderedBy[String(l.execute_id)] = num(l.order_quantity); });
        const stamp = (arr) => (arr || []).map((r) => {
          const ek = String(r.execute_id);
          if (!(ek in orderedBy)) return r;
          const ordered = orderedBy[ek];
          const planned = num(r.planned_quantity);
          const newTotal = num(r.total_ordered_quantity) + ordered;
          return Object.assign({}, r, {
            purchase_order: poNum,
            order_quantity: ordered,
            total_ordered_quantity: newTotal,
            remaining_quantity: Math.max(0, planned - newTotal)
          });
        });
        $page.variables.execLinesAllArray = stamp($page.variables.execLinesAllArray);
        $page.variables.execLinesArray = stamp($page.variables.execLinesArray);
        // CRITICAL: rebuild the data-grid provider — the grid binds to execGridData, not the array,
        // so without this the PO column stays blank even though the KPI (bound to the array) updates.
        $page.variables.execGridData = $page.functions.initExecGridData($page.variables.execLinesArray);

        $page.variables.poSaving = false;
        $page.variables.poDrawerOpen = false;
        await this.notify(context, 'Purchase Order Created', 'PO ' + (poNum || '') + ' created for ' + lines.length + ' line(s).', 'confirmation');
      } catch (error) {
        $page.variables.poSaving = false;
        const msg = (error && error.message)
          || (error && error.body && (error.body.detail || error.body.message))
          || 'Unknown error creating the purchase order.';
        try {
          await Actions.callRest(context, {
            endpoint: 'PDSCBUDetails/postPDSCOrclRestApi',
            headers: { 'R_PAGE_NAME': PAGE, 'R_TRACE_ID': $application.variables.traceIdDisplay || null, 'R_USER_NAME': user },
            body: { p_api_name: failed, p_debug_message: typeof msg === 'string' ? msg : JSON.stringify(msg) }
          });
        } catch (e) { /* logging best-effort */ }
        await this.notify(context, 'Purchase Order failed', typeof msg === 'string' ? msg : JSON.stringify(msg), 'error', 'persist');
      }
    }

    // Re-read the just-created PO from Fusion (authoritative line + schedule detail) and persist each
    // line into RITE_PDSC_ORACLE_PO_DETAILS via the ORDS POST handler. The Cost Tracker / Oracle PO
    // view join that table on po_number; project_task_name + project_owning_org MUST be non-null or
    // the Cost Tracker SQL (col = nvl(:param, col)) silently drops the row. Field map mirrors
    // test-data/backfill_oracle_po_details.py. staged `lines` supply project/task/req per item.
    async persistOraclePoDetails(context, poNum, lines, h, user) {
      if (!poNum) return;
      const dp = (v) => (typeof v === 'string' && v.indexOf('T') >= 0) ? v.split('T')[0] : v;
      // Map staged lines by item number for project/task/requisition context.
      const byItem = Object.create(null);
      (lines || []).forEach((l) => { if (l && l.item_number != null) byItem[String(l.item_number)] = l; });

      const r = await Actions.callRest(context, {
        endpoint: 'FusionFSCM/getPurchaseOrders',
        uriParams: { q: "OrderNumber='" + String(poNum).replace(/'/g, "''") + "'", expand: 'lines,lines.schedules', onlyData: true, limit: 1 }
      });
      const items = (r && r.body && Array.isArray(r.body.items)) ? r.body.items : [];
      if (!items.length) return;
      const hdr = items[0];
      const lineArr = (hdr.lines && Array.isArray(hdr.lines.items)) ? hdr.lines.items
        : (Array.isArray(hdr.lines) ? hdr.lines : []);

      for (let i = 0; i < lineArr.length; i++) {
        const l = lineArr[i];
        const sArr = (l.schedules && Array.isArray(l.schedules.items)) ? l.schedules.items
          : (Array.isArray(l.schedules) ? l.schedules : []);
        const s = sArr[0] || {};
        const st = byItem[String(l.Item)] || {};
        const taskName = st.task_name || st.task_number || 'N/A';
        const owningOrg = st.project_owning_org || h.businessUnit || 'N/A';
        const net = num(l.Ordered), tax = num(s.TotalTax);
        const body = {
          po_pk_id: String(hdr.POHeaderId) + String(l.POLineId),
          po_header_id: hdr.POHeaderId, po_line_id: l.POLineId, po_number: hdr.OrderNumber,
          business_unit: hdr.ProcurementBU, currency_code: hdr.CurrencyCode, document_status: hdr.Status,
          line_status: hdr.Status, po_creation_date: dp(hdr.CreationDate),
          // purchaseOrders REST exposes no Submit/Approved/Revised date; OrderDate is the order/approval
          // date (null until ordered), LastUpdateDate the last-revision date. submit_date stays null.
          approved_date: dp(hdr.OrderDate), revised_date: dp(hdr.LastUpdateDate),
          buyer: hdr.Buyer, supplier: hdr.Supplier, supplier_site: hdr.SupplierSite,
          project_number: st.project_number || h.projectNumber, requisition_number: st.requisition_number,
          project_task_number: st.task_number, project_task_name: taskName, project_owning_org: owningOrg,
          line_num: l.LineNumber, po_line: l.LineNumber, line_type: l.LineType,
          item_number: l.Item, item_description: l.Description, line_description: l.Description,
          purchasing_category: l.Category, ordered_quantity: l.Quantity, quantity: l.Quantity,
          quantity_ordered: l.Quantity, uom: l.UOM, unit_price: l.Price,
          ordered_amount: l.Ordered, order_amount: l.Ordered,
          total_amount: net + tax, line_total: net + tax,
          line_tax: s.TotalTax, need_by_date: dp(s.RequestedDeliveryDate), promised_date: dp(s.PromisedDeliveryDate),
          requested_ship_date: dp(s.RequestedShipDate), promised_ship_date: dp(s.PromisedShipDate),
          destination_type_code: s.DestinationType, match_option: s.InvoiceMatchOption,
          match_appr_level: s.MatchApprovalLevelCode, receive_close_tolerance: s.ReceiptCloseTolerancePercent,
          receipt_days_exception_code: s.ReceiptDateExceptionActionCode,
          days_early_receipt_allowed: s.EarlyReceiptToleranceDays, days_late_receipt_allowed: s.LateReceiptToleranceDays,
          quantity_received: s.QuantityReceived, quantity_accepted: s.QuantityAccepted,
          quantity_rejected: s.QuantityRejected, linloc_qty_billed: s.QuantityBilled,
          quantity_cancelled: s.QuantityCancelled, consignment_quantity: null
        };
        try { await Actions.callRest(context, { endpoint: 'PDSCBUDetails/postPDSCOraclePODetails', body }); }
        catch (e) { /* per-line best-effort */ }
      }
    }

    async notify(context, summary, message, type, displayMode) {
      await Actions.fireNotificationEvent(context, { summary, message, severity: type, type, displayMode: displayMode || 'transient' });
    }
  }

  return CreatePurchaseOrder;
});
