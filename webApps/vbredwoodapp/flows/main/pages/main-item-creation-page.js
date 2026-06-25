/* Copyright (c) 2026, Oracle and/or its affiliates */
define([], function () {
  'use strict';

  var PageModule = function PageModule() {};

  // ── itemsV2 payload builders (ported verbatim from the original app
  //    item-creation-start-page.js: createitem / createchild / savedata) ──

  // Fusion itemsV2 body for the master (org 000) item. `data` is $page.variables.form.
  // NOTE (verified on dev20): do NOT send Template — itemsV2 rejects the LOV's template
  // name (EGP-2776160). PrimaryUOMValue must be a real unit NAME (e.g. "Each"), not a UOM
  // class, which is why the UOM LOV now supplies Description (see vbEnterChain).
  PageModule.prototype.createitem = function (data) {
    return {
      "OrganizationCode": "000",
      "ItemClass": "Root Item Class",
      "ItemNumber": data.itemNumber,
      "ItemDescription": data.description,
      "ItemStatusValue": data.status,
      "PrimaryUOMValue": data.uom,
      "LifecyclePhaseValue": data.lifecycle
    };
  };

  // Fusion itemsV2 body to assign the master item to the chosen inventory org.
  // `itemid` is the ItemId returned by the master create. NOTE (verified on dev20):
  // do NOT send ItemDescription here — updating a master-owned attribute at the org level
  // raises a privilege error (EGP-2775801). Keep the child minimal (link + org-level attrs).
  PageModule.prototype.createchild = function (data, itemid) {
    return {
      "OrganizationCode": data.organizationcode,
      "ItemId": itemid,
      "ItemClass": "Root Item Class",
      "ItemNumber": data.itemNumber,
      "ItemStatusValue": data.status,
      "PrimaryUOMValue": data.uom,
      "LifecyclePhaseValue": data.lifecycle
    };
  };

  // ORDS persist body (PDSCBUDetails/postPDSCCreateItem). `itemid` from the master
  // create, `orgid` from the org-assignment response.
  PageModule.prototype.savedata = function (data, itemid, orgid) {
    return {
      "business_unit": data.businessUnit,
      "inventory_item_id": itemid,
      "item_desc": data.description,
      "item_number": data.itemNumber,
      "organization_code": data.organizationcode,
      "organization_id": orgid,
      "unit_of_measure": data.uom
    };
  };

  return PageModule;
});
