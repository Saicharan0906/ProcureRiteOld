/* Copyright (c) 2026, Oracle and/or its affiliates */
define(['vb/action/actionChain', 'vb/action/actions'], (ActionChain, Actions) => {
  'use strict';

  // Read an attribute off the clicked element (across the composed/shadow path) — same technique
  // as editRow's readRow. The Item On Hand link carries data-ohrow = the grid row index.
  function readAttr(event, attr) {
    if (!event) return null;
    const c = [];
    try { if (typeof event.composedPath === 'function') c.push.apply(c, event.composedPath()); } catch (e) { /* noop */ }
    if (event.target) c.push(event.target);
    const orig = event.detail && event.detail.originalEvent;
    if (orig) {
      try { if (typeof orig.composedPath === 'function') c.push.apply(c, orig.composedPath()); } catch (e) { /* noop */ }
      if (orig.target) c.push(orig.target);
    }
    for (let i = 0; i < c.length; i++) {
      let n = c[i];
      while (n && n.getAttribute) {
        const v = n.getAttribute(attr);
        if (v != null && v !== '') return v;
        n = n.parentElement;
      }
    }
    return null;
  }

  /**
   * Item On Hand hyperlink click: resolve the clicked grid row (data-ohrow index -> planLinesArray),
   * fetch its on-hand breakdown from LIVE Fusion REST (inventoryOnhandBalances, by ItemNumber +
   * OrganizationCode) into onHandArray, then open the On Hand Details dialog.
   *
   * Fusion returns one row per org/subinventory/locator/lot, so we aggregate by org+subinventory
   * (summing PrimaryQuantity) and map to the dialog's field names (organization_name /
   * onhand_subinventory / total_onhand_qty) so the dialog markup is unchanged. Replaces the old
   * ORDS getPDSCItemOnHand (RITE_PDSC_ITEM_ONHAND cache) with the live source of truth.
   */
  class OpenOnHand extends ActionChain {
    async run(context, { event }) {
      const { $page } = context;
      const raw = readAttr(event, 'data-ohrow');
      const idx = (raw == null || raw === '') ? -1 : parseInt(raw, 10);
      const rows = $page.variables.planLinesArray || [];
      const row = (idx >= 0 && idx < rows.length) ? rows[idx] : null;

      $page.variables.onHandArray = [];
      if (row) {
        const itemNumber = row.item_number || '';
        const orgCode = row.organization_code || '';
        $page.variables.onHandItem = itemNumber;
        $page.variables.onHandOrg = row.inv_org_name || orgCode || '';
        $page.variables.onHandTitle = itemNumber + ($page.variables.onHandOrg ? (' @ ' + $page.variables.onHandOrg) : '');

        if (itemNumber) {
          // inventoryOnhandBalances needs a q finder. Scope to this item ONLY, with the value
          // QUOTED (and single-quotes escaped) so item numbers containing hyphens/spaces don't
          // break the ViewCriteria parser (error 29140). We deliberately do NOT filter by
          // OrganizationCode: the plan line's organization_code is not always a clean inventory
          // org code, and an unquoted/mismatched value 400s or silently returns nothing — so we
          // pull the item's on-hand across all orgs and show the per-org breakdown.
          const qItem = "ItemNumber='" + String(itemNumber).replace(/'/g, "''") + "'";
          try {
            const r = await Actions.callRest(context, {
              endpoint: 'FusionFSCM/getInventoryOnhandBalances',
              uriParams: {
                q: qItem, limit: 500, onlyData: true,
                fields: 'ItemNumber,OrganizationCode,SubinventoryCode,PrimaryQuantity,PrimaryUOMCode'
              }
            });
            const balances = (r && r.body && Array.isArray(r.body.items)) ? r.body.items : [];
            const agg = Object.create(null);
            let total = 0;
            for (let i = 0; i < balances.length; i++) {
              const b = balances[i];
              const org = b.OrganizationCode || orgCode || '';
              const sub = b.SubinventoryCode || '';
              const qty = Number(b.PrimaryQuantity) || 0;
              const key = org + '' + sub;
              if (!agg[key]) agg[key] = { organization_name: org, onhand_subinventory: sub, total_onhand_qty: 0, uom: b.PrimaryUOMCode || '' };
              agg[key].total_onhand_qty += qty;
              total += qty;
            }
            $page.variables.onHandArray = Object.keys(agg).map((k) => agg[k]);
            if ($page.variables.onHandArray.length) {
              $page.variables.onHandTitle = itemNumber
                + ($page.variables.onHandOrg ? (' @ ' + $page.variables.onHandOrg) : '')
                + ' — Total on hand: ' + total;
            }
          } catch (e) { /* leave empty on error */ }
        }
      } else {
        $page.variables.onHandTitle = 'Could not resolve the selected line';
      }

      // Always open the dialog so the click is visibly acknowledged.
      try { await Actions.callComponentMethod(context, { selector: '#onHandDialog', method: 'open' }); } catch (e) { /* best-effort */ }
    }
  }

  return OpenOnHand;
});
