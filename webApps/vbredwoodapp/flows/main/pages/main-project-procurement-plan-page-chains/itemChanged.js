/* Copyright (c) 2026, Oracle and/or its affiliates */
define([
  'vb/action/actionChain'
], (ActionChain) => {
  'use strict';

  /** Item select cascade: set Item Number + auto-fill Item Description / UOM from the LOV row. */
  class ItemChanged extends ActionChain {
    async run(context, { detail }) {
      const { $page } = context;
      // oj-select-single's value-item-changed event carries the selected row in detail.value
      // (an ItemContext { data, key, metadata }). The item comes from the Fusion getItems SDP
      // (raw fields ItemNumber / ItemDescription / PrimaryUOMValue). Setting item_number HERE
      // (not relying on the value binding) is what satisfies the "Item Number is required" check.
      const ctx = detail && (detail.value || detail.itemContext);
      const d = ctx && ctx.data;
      const key = ctx && ctx.key;
      if (!d && key == null) return;
      const data = d || {};
      $page.variables.planForm = Object.assign({}, $page.variables.planForm, {
        item_number: data.ItemNumber != null ? data.ItemNumber
          : (data.item_number != null ? data.item_number
          : (key != null ? key : $page.variables.planForm.item_number)),
        item_desc: data.ItemDescription != null ? data.ItemDescription : (data.description != null ? data.description : ''),
        uom: data.PrimaryUOMValue != null ? data.PrimaryUOMValue : (data.unit_of_measure != null ? data.unit_of_measure : ''),
        item_onhand: data.item_onhand != null ? data.item_onhand : null
      });
    }
  }

  return ItemChanged;
});
