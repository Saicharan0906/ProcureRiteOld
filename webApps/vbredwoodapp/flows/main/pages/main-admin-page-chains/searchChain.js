/* Copyright (c) 2026, Oracle and/or its affiliates */
define([
  'vb/action/actionChain',
  'vb/action/actions'
], (ActionChain, Actions) => {
  'use strict';

  /**
   * Business Unit selected: capture the BU id, then load the existing Application
   * Maintenance config for that BU (PDSCBUDetails/getPDSCAppMaintenance) and populate
   * the editable form fields. Mirrors the original SearchActionChain + SelectValueItemChangeChain.
   *
   * @param {Object} context
   * @param {Object} params
   * @param {any} params.key
   * @param {any} params.data
   */
  class SearchChain extends ActionChain {
    async run(context, { key, data } = {}) {
      const { $application, $page } = context;
      const $variables = $page.variables;
      const user = $application.variables.user || 'ProcureRite';

      // Capture BusinessUnitID from the selected LOV row, if present.
      if (data && data.bu_id != null) {
        $variables.headerObj.BusinessUnitID = data.bu_id;
      }

      const bu = $variables.headerObj.buname;
      if (!bu) {
        return;
      }

      const response = await Actions.callRest(context, {
        endpoint: 'PDSCBUDetails/getPDSCAppMaintenance',
        uriParams: {
          business_unit: bu,
          P_USERNAME: user
        }
      });

      const items = (response && response.body && Array.isArray(response.body.items)) ? response.body.items : [];

      // Enable the editable fields once a BU has been chosen (matches isenable=false).
      $variables.isenable = false;

      if (items.length === 0) {
        // No saved config for this BU: clear the sub-objects.
        $variables.headerObj.purchaseReq = {};
        $variables.headerObj.purchaseOrder = {};
        $variables.headerObj.receipt = {};
        $variables.headerObj.rfq = {};
        $variables.headerObj.onHand = null;
        $variables.headerObj.instance = null;
        $variables.headerObj.projectTemplate = null;
        $variables.headerObj.sequence = null;

        await Actions.fireNotificationEvent(context, {
          summary: 'No Data',
          message: 'No existing configuration found for this Business Unit.',
          severity: 'info',
          type: 'info',
          displayMode: 'transient'
        });
        return;
      }

      const r = items[0];

      $variables.headerObj.BusinessUnitID = r.business_unit_id != null ? r.business_unit_id : $variables.headerObj.BusinessUnitID;
      $variables.headerObj.instance = r.instance_url;
      $variables.headerObj.onHand = r.show_on_hand;
      $variables.headerObj.projectTemplate = r.project_template;
      $variables.headerObj.sequence = r.app_main_seq_id;

      $variables.headerObj.purchaseReq.externallmanaged = r.externally_managed;
      $variables.headerObj.purchaseReq.NegotiatedByPreparer = r.negotiated_by_preparer;

      $variables.headerObj.purchaseOrder.buyerManagedTransport = r.buyer_managed_transport;
      $variables.headerObj.purchaseOrder.receiptRequired = r.receipt_required;
      $variables.headerObj.purchaseOrder.inspectionRequired = r.inspection_required;
      $variables.headerObj.purchaseOrder.payonreceipt = r.pay_on_receipt;
      $variables.headerObj.purchaseOrder.receiptRoutingName = r.receipt_routing;
      $variables.headerObj.purchaseOrder.receiptRoutingId = r.receipt_routing_id;
      $variables.headerObj.purchaseOrder.invoiceCloseTolerancepercent = r.invoice_close_tolerance_percent;
      $variables.headerObj.purchaseOrder.invoiceMatchOptionCode = r.invoice_match_option_code;
      $variables.headerObj.purchaseOrder.receiptCloseTolerancePercent = r.receipt_close_tolerance_percent;
      $variables.headerObj.purchaseOrder.requiredAcknowledgment = r.required_acknowledgment;
      $variables.headerObj.purchaseOrder.supplierCommunicationMethod = r.supplier_communication_method;

      $variables.headerObj.receipt.receiptSourceCode = r.receipt_source_code;
      $variables.headerObj.receipt.sourceDocumentCode = r.source_document_code;
      $variables.headerObj.receipt.transactionType = r.transaction_type;
      $variables.headerObj.receipt.autoTransactCode = r.auto_transact_code;

      $variables.headerObj.rfq.negotiationType = r.negotiation_type;
      $variables.headerObj.rfq.negotiationStyleId = r.negotiation_styleid;
      $variables.headerObj.rfq.pricePrecision = r.price_precision;
      $variables.headerObj.rfq.negotiationLayoutName = r.negotiation_layout_name;
      $variables.headerObj.rfq.responseLayoutName = r.response_layout_name;
      $variables.headerObj.rfq.responseVisibility = r.response_visibility;
      $variables.headerObj.rfq.rankingMethod = r.ranking_method;
      $variables.headerObj.rfq.outcome = r.rfq_outcome;
      $variables.headerObj.rfq.contractTermsLayout = r.contract_terms_layout;
      $variables.headerObj.rfq.groupType = r.group_type;
      $variables.headerObj.rfq.DisplayTargetPriceFlag = r.display_target_price_flag;
      $variables.headerObj.rfq.linetype = r.line_type;
      $variables.headerObj.rfq.linetypeId = r.line_type_id;
      $variables.headerObj.rfq.PriceBreakTypeCode = r.price_break_type;
    }
  }

  return SearchChain;
});
