/* Copyright (c) 2026, Oracle and/or its affiliates */
define(['vb/action/actionChain', 'vb/action/actions'], (ActionChain, Actions) => {
  'use strict';

  /** Create Receipt primary action: require a selected line, then open the drawer prefilled. */
  class OpenCreateReceiptChain extends ActionChain {
    async run(context) {
      const { $page } = context;
      const row = $page.variables.selectedReceiptRow;
      if (!row) {
        await Actions.fireNotificationEvent(context, {
          summary: 'Select a line',
          message: 'Select a purchase order line in the grid before creating a receipt.',
          severity: 'info', type: 'info', displayMode: 'transient'
        });
        return;
      }
      // Fetch the PO ONCE (live) to (a) gate on status and (b) resolve the receiving org. The Fusion
      // string finder needs the value QUOTED ('US165341') — the app's connection returns zero rows
      // without quotes (curl was lenient); mirrors refreshStatusChain (PR-086).
      let po = null;
      if (row.po_number) {
        try {
          const r = await Actions.callRest(context, {
            endpoint: 'FusionFSCM/getPurchaseOrders',
            uriParams: { q: "OrderNumber='" + String(row.po_number).replace(/'/g, "''") + "'", expand: 'lines,lines.schedules', onlyData: true, limit: 1 }
          });
          const body = r && r.body;
          const items = body && (Array.isArray(body.items) ? body.items : (body.OrderNumber ? [body] : []));
          po = items && items.length ? items[0] : null;
        } catch (e) { /* best-effort */ }
      }

      // GATE: only a PO that is Open (Approved and open for receiving) can be received — same intent
      // as the old app's isStatusNotApproved check. Block Incomplete / Pending Approval / Closed for
      // Receiving etc. up front instead of letting the user submit and hit a Fusion error.
      const poStatus = po && po.Status ? po.Status : (row.line_status || '');
      if (poStatus && poStatus !== 'Open') {
        await Actions.fireNotificationEvent(context, {
          summary: 'Cannot receive yet',
          message: 'PO ' + row.po_number + ' is in "' + poStatus + '" status. It must be Approved (Open) before you can create a receipt.',
          severity: 'warning', type: 'warning', displayMode: 'persist'
        });
        return;
      }

      // Resolve THIS row's PO line so the receipt targets the right line. CRITICAL for multi-line POs:
      // expand=lines on the header TRUNCATES the lines array (returns only line 1 — PR-095), so we must
      // read the line from the child resource purchaseOrders/{POHeaderId}/child/lines, matched by
      // POLineId = row.po_line_id. Without this every "remaining line" receipt fell back to line 1 (now
      // closed after its first full receipt) -> Fusion "you cannot receive the PO shipment because it is
      // not open" (PR-101). Capture LineNumber -> getreceiptdata's DocumentLineNumber, and the schedule
      // ShipToOrganizationCode when the cache row's org is blank.
      const headerId = row.po_header_id || (po && po.POHeaderId);
      if (headerId && row.po_line_id) {
        try {
          const lr = await Actions.callRest(context, {
            endpoint: 'FusionFSCM/getPurchaseOrderLines',
            uriParams: {
              POHeaderId: String(headerId),
              q: "POLineId=" + String(row.po_line_id),
              expand: 'schedules', onlyData: true, limit: 5
            }
          });
          const lbody = lr && lr.body;
          const lines = (lbody && Array.isArray(lbody.items)) ? lbody.items : [];
          const ln = lines.find((x) => String(x.POLineId) === String(row.po_line_id)) || lines[0];
          if (ln) {
            const upd = {};
            if (ln.LineNumber != null) upd.line_num = ln.LineNumber;
            if (!row.organization_code) {
              const sch = ln.schedules ? (ln.schedules.items || ln.schedules) : [];
              const s = (Array.isArray(sch) && sch.length) ? sch[0] : null;
              if (s && s.ShipToOrganizationCode) upd.organization_code = s.ShipToOrganizationCode;
            }
            if (Object.keys(upd).length) {
              Object.assign(row, upd);
              $page.variables.selectedReceiptRow = Object.assign({}, row);
            }
          }
        } catch (e) { /* best-effort; falls back to row.line_num / 1 */ }
      }

      // A PO line can be received in MULTIPLE receipts (partial receiving). quantity_received is the
      // cumulative SUCCESS-receipt total (summed by getPDSCMaterialAlloc), so the outstanding amount is
      // ordered - already received. Prefill the REMAINING qty (not the full ordered — which on a 2nd
      // receipt would default to the whole line again), and block a line that is already fully received.
      const ordered = Number(row.ordered_quantity) || 0;
      const received = Number(row.quantity_received) || 0;
      const remaining = Math.max(0, ordered - received);
      if (ordered > 0 && remaining <= 0) {
        await Actions.fireNotificationEvent(context, {
          summary: 'Fully received',
          message: 'PO ' + row.po_number + ' line ' + (row.line_num || '') + ' is already fully received (' + received + ' of ' + ordered + ').',
          severity: 'info', type: 'info', displayMode: 'transient'
        });
        return;
      }
      row.remaining_quantity = remaining;
      $page.variables.selectedReceiptRow = Object.assign({}, row);
      $page.variables.rcvForm = { received_quantity: remaining > 0 ? remaining : (ordered || null) };
      $page.variables.rcvDrawerOpen = true;
    }
  }

  return OpenCreateReceiptChain;
});
