/* Copyright (c) 2026, Oracle and/or its affiliates */
define(['vb/action/actionChain', 'vb/action/actions'], (ActionChain, Actions) => {
  'use strict';

  // Best-effort error text from a failed callRest response.
  function errFrom(resp) {
    const b = resp && resp.body;
    return (b && (b.detail || b.message)) ||
      (typeof b === 'string' ? b : null) ||
      (resp && resp.statusText) || 'API Error';
  }

  // Re-fetch all material-allocation lines for the current project and refresh the grid.
  async function reloadProject(context) {
    const { $page } = context;
    const pn = $page.variables.planHeader && $page.variables.planHeader.projectNumber;
    if (!pn) return;
    const PAGE = 500;
    const all = [];
    let offset = 0;
    for (let guard = 0; guard < 100; guard++) {
      let body = null;
      try {
        const r = await Actions.callRest(context, {
          endpoint: 'PDSCBUDetails/getPDSCMaterialAlloc',
          uriParams: { p_item_number: '', p_project_number: pn, p_po_number: '', limit: PAGE, offset }
        });
        body = r && r.body;
      } catch (e) { break; }
      const items = (body && Array.isArray(body.items)) ? body.items : [];
      for (let i = 0; i < items.length; i++) all.push(items[i]);
      if (items.length === 0 || body.hasMore !== true) break;
      offset += items.length;
    }
    all.forEach((r, i) => { r.uid = i + 1; });
    $page.variables.receiptLinesAllArray = all;
    $page.variables.receiptLinesArray = all;
  }

  /**
   * Create a receipt against the selected purchase order line. Mirrors the original app:
   *   stage draft (ORDS) -> read back -> app maintenance -> Fusion receivingReceiptRequests
   *   POST -> processing errors (on failure) -> persist final state (ORDS) -> refresh grid.
   */
  class CreateReceiptSubmitChain extends ActionChain {
    async run(context) {
      const { $application, $page, $functions } = context;
      const user = $application.variables.user || 'ProcureRite';
      const traceId = $application.variables.traceIdDisplay || null;
      const pageName = 'Receiving';

      const row = $page.variables.selectedReceiptRow;
      const qty = Number($page.variables.rcvForm && $page.variables.rcvForm.received_quantity);

      if (!row) {
        await Actions.fireNotificationEvent(context, {
          summary: 'Select a line', message: 'No purchase order line is selected.',
          severity: 'error', type: 'error', displayMode: 'transient'
        });
        return;
      }
      if (!(qty >= 1)) {
        await Actions.fireNotificationEvent(context, {
          summary: 'Invalid quantity', message: 'Received quantity must be 1 or more.',
          severity: 'error', type: 'error', displayMode: 'transient'
        });
        return;
      }
      // Partial receiving guard: a line can be received over several receipts, but not beyond its
      // outstanding (ordered - already received) qty. remaining_quantity is set in openCreateReceiptChain.
      const remaining = Number(row.remaining_quantity);
      if (!isNaN(remaining) && remaining > 0 && qty > remaining) {
        await Actions.fireNotificationEvent(context, {
          summary: 'Exceeds remaining',
          message: 'Only ' + remaining + ' remaining to receive on this line (ordered ' + row.ordered_quantity + ', already received ' + (Number(row.quantity_received) || 0) + ').',
          severity: 'error', type: 'error', displayMode: 'persist'
        });
        return;
      }

      $page.variables.rcvSubmitting = true;
      const hdrs = { 'R_PAGE_NAME': pageName, 'R_TRACE_ID': traceId, 'R_USER_NAME': user };
      let storeApiName;

      try {
        // 1. Stage a draft receipt row in ORDS.
        storeApiName = 'PDSCBUDetails/postPDSCGetReceiptDetailsForExec';
        const stageBody = $functions.savereceiptdata(Object.assign({}, row, { quantity_received: qty }));
        const stageResp = await Actions.callRest(context, {
          endpoint: 'PDSCBUDetails/postPDSCGetReceiptDetailsForExec', body: stageBody, headers: hdrs
        });
        if (!stageResp.ok) throw new Error(errFrom(stageResp));

        // 2. Read the staged row back (carries pdsc_receipt_id).
        storeApiName = 'PDSCBUDetails/getPDSCGetReceiptDetailsForExec';
        const readResp = await Actions.callRest(context, {
          endpoint: 'PDSCBUDetails/getPDSCGetReceiptDetailsForExec',
          uriParams: { p_execute_id: row.execute_id, p_po_header_id: row.po_header_id }
        });
        const items = (readResp.body && readResp.body.items) || [];
        const staged = items.length ? items[items.length - 1] : {
          pdsc_receipt_id: null, execute_id: row.execute_id, po_id: row.po_header_id,
          item_number: row.item_number, order_quantity: row.ordered_quantity, received_quantity: qty
        };

        // 3. Receipt source / transaction-type constants for this Business Unit.
        storeApiName = 'PDSCBUDetails/getPDSCAppMaintenance';
        const amResp = await Actions.callRest(context, {
          endpoint: 'PDSCBUDetails/getPDSCAppMaintenance',
          uriParams: { business_unit: row.business_unit, P_USERNAME: user }
        });
        const appMaint = (amResp.body && amResp.body.items && amResp.body.items[0]) || {};

        // 4. Build the Fusion payload and create the receipt.
        storeApiName = 'Create_Receipt/post11_13_18_05ReceivingReceiptRequests';
        const payload = $functions.getreceiptdata(row.po_number, { received_quantity: qty }, [row], appMaint);
        const fusionResp = await Actions.callRest(context, {
          endpoint: 'Create_Receipt/post11_13_18_05ReceivingReceiptRequests', body: payload
        });
        if (!fusionResp.ok) throw new Error(errFrom(fusionResp));

        const fb = fusionResp.body || {};
        const success = fb.ReturnStatus === 'SUCCESS';
        let resultMsg;
        if (success) {
          staged.receipt_number = fb.ReceiptNumber;
          staged.status = fb.ReturnStatus;
          staged.oracle_receipt_id = fb.ReceiptHeaderId;
          resultMsg = 'Receipt ' + (fb.ReceiptNumber || '') + ' created for PO ' + row.po_number + '.';
        } else {
          let errMsg = fb.ReturnStatus || 'Receipt creation failed.';
          try {
            const txnId = fb.lines && fb.lines.items && fb.lines.items[0] && fb.lines.items[0].InterfaceTransactionId;
            if (fb.HeaderInterfaceId && txnId) {
              const errResp = await Actions.callRest(context, {
                endpoint: 'Create_Receipt/ReciptErrors',
                uriParams: { HeaderInterfaceId: fb.HeaderInterfaceId, InterfaceTransactionId: txnId }
              });
              const e0 = errResp.body && errResp.body.items && errResp.body.items[0];
              if (e0 && e0.ErrorMessage) errMsg = e0.ErrorMessage;
            }
          } catch (e) { /* ignore error-lookup failure */ }
          staged.status = fb.ReturnStatus;
          staged.error_message = errMsg;
          resultMsg = errMsg;
        }

        // 5. Persist the final receipt state back to ORDS.
        storeApiName = 'PDSCBUDetails/postPDSCGetReceiptDetailsForExec';
        await Actions.callRest(context, {
          endpoint: 'PDSCBUDetails/postPDSCGetReceiptDetailsForExec',
          body: $functions.savereceiptdata1(staged), headers: hdrs
        });

        // 6. Notify, close, refresh.
        await Actions.fireNotificationEvent(context, {
          summary: success ? 'Receipt created' : 'Receipt not created',
          message: resultMsg,
          severity: success ? 'confirmation' : 'error',
          type: success ? 'confirmation' : 'error',
          displayMode: success ? 'transient' : 'persist'
        });

        $page.variables.rcvDrawerOpen = false;
        $page.variables.rcvForm = { received_quantity: null };
        await reloadProject(context);

        // The reloaded rows come from getPDSCMaterialAlloc, which reads the (not-yet-refreshed)
        // oracle_po_details received qty and returns NULL receipt_number — so a just-created receipt
        // wouldn't show. Stamp the new receipt onto the matching row so it reflects immediately.
        if (success) {
          const recNum = fb.ReceiptNumber;
          // Stamp ONLY the received line. Match by po_line_id (multi-line POs share po_number + item,
          // so the old po_number+item match stamped every line of the PO — PR-099). Fall back to
          // po_number+item for rows without a line id (single-line / unsynced).
          const sameLine = (rr) => row.po_line_id != null
            ? String(rr.po_line_id) === String(row.po_line_id)
            : (String(rr.po_number) === String(row.po_number) && String(rr.item_number) === String(row.item_number));
          const stamp = (arr) => (arr || []).map((rr) =>
            sameLine(rr)
              ? Object.assign({}, rr, { quantity_received: (Number(rr.quantity_received) || 0) + qty, receipt_number: recNum })
              : rr);
          $page.variables.receiptLinesAllArray = stamp($page.variables.receiptLinesAllArray);
          $page.variables.receiptLinesArray = stamp($page.variables.receiptLinesArray);
        }

      } catch (error) {
        const errMessage = (error && error.message) || JSON.stringify(error);
        try {
          await Actions.callRest(context, {
            endpoint: 'PDSCBUDetails/postPDSCOrclRestApi', headers: hdrs,
            body: { p_api_name: storeApiName, p_debug_message: errMessage }
          });
        } catch (e) { /* logging is best-effort */ }
        await Actions.fireNotificationEvent(context, {
          summary: 'ERROR', message: errMessage, severity: 'error', type: 'error', displayMode: 'persist'
        });
      } finally {
        $page.variables.rcvSubmitting = false;
      }
    }
  }

  return CreateReceiptSubmitChain;
});
