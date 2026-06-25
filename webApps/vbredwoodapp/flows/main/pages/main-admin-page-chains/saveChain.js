/* Copyright (c) 2026, Oracle and/or its affiliates */
define([
  'vb/action/actionChain',
  'vb/action/actions'
], (ActionChain, Actions) => {
  'use strict';

  /**
   * Primary action (Save): builds the exact postPDSCAppMaintenance body shape from the
   * original page module getsaveData(), posts it, and on success shows a confirmation toast.
   * On error (or !response.ok), best-effort logs via postPDSCOrclRestApi then shows a
   * persist error toast. Mirrors the original SaveActionChain.
   */
  class SaveChain extends ActionChain {
    async run(context) {
      const { $application, $page } = context;
      const data = $page.variables.headerObj || {};
      const user = $application.variables.user || 'ProcureRite';
      const pageName = 'Application Maintenance';
      let storeApiName;

      const po = data.purchaseOrder || {};
      const pr = data.purchaseReq || {};
      const rcpt = data.receipt || {};
      const rfq = data.rfq || {};

      try {
        if (!data.buname) {
          await Actions.fireNotificationEvent(context, {
            summary: 'Required fields cannot be left blank',
            message: 'Please select a Business Unit before saving.',
            severity: 'error',
            type: 'error',
            displayMode: 'transient'
          });
          return;
        }

        const saveData = {
          'BUSINESS_UNIT': data.buname,
          'BUSINESS_UNIT_ID': data.BusinessUnitID,
          'INSTANCE_URL': data.instance,
          'EXTERNALLY_MANAGED': pr.externallmanaged,
          'NEGOTIATED_BY_PREPARER': pr.NegotiatedByPreparer,
          'BUYER_MANAGED_TRANSPORT': po.buyerManagedTransport,
          'RECEIPT_REQUIRED': po.receiptRequired,
          'INSPECTION_REQUIRED': po.inspectionRequired,
          'PAY_ON_RECEIPT': po.payonreceipt,
          'RECEIPT_ROUTING': po.receiptRoutingName,
          'RECEIPT_ROUTING_ID': po.receiptRoutingId,
          'INVOICE_CLOSE_TOL_PERCENT': po.invoiceCloseTolerancepercent,
          'INVOICE_MATCH_OPTION_CODE': po.invoiceMatchOptionCode,
          'RECEIPT_CLOSE_TOL_PERCENT': po.receiptCloseTolerancePercent,
          'REQUIRED_ACKNOWLEDGMENT': po.requiredAcknowledgment,
          'SUPPLIER_COMMUNICATION_METHOD': po.supplierCommunicationMethod,
          'RECEIPT_SOURCE_CODE': rcpt.receiptSourceCode,
          'SOURCE_DOCUMENT_CODE': rcpt.sourceDocumentCode,
          'TRANSACTION_TYPE': rcpt.transactionType,
          'AUTO_TRANSACT_CODE': rcpt.autoTransactCode,
          'NEGOTIATION_TYPE': rfq.negotiationType,
          'NEGOTIATION_STYLEID': rfq.negotiationStyleId,
          'PRICE_PRECISION': rfq.pricePrecision,
          'NEGOTIATION_LAYOUT_NAME': rfq.negotiationLayoutName,
          'RESPONSE_LAYOUT_NAME': rfq.responseLayoutName,
          'RESPONSE_VISIBILITY': rfq.responseVisibility,
          'RANKING_METHOD': rfq.rankingMethod,
          'RFQ_OUTCOME': rfq.outcome,
          'CONTRACT_TERMS_LAYOUT': rfq.contractTermsLayout,
          'GROUP_TYPE': rfq.groupType,
          'DISPLAY_TARGET_PRICE_FLAG': rfq.DisplayTargetPriceFlag,
          'LINE_TYPE': rfq.linetype,
          'LINE_TYPE_ID': rfq.linetypeId,
          'PRICE_BREAK_TYPE': rfq.PriceBreakTypeCode,
          'CREATED_BY': data.createdBy || ($application.user && $application.user.fullName) || user,
          'SHOW_ON_HAND': data.onHand,
          'INVOICE_MATCH_OPTION': po.invoiceMatchOptionCode,
          'PROJECT_TEMPLATE': data.projectTemplate,
          'APP_MAIN_SEQ_ID': data.sequence
        };

        storeApiName = '/postPDSCAppMaintenance';
        const response = await Actions.callRest(context, {
          endpoint: 'PDSCBUDetails/postPDSCAppMaintenance',
          body: saveData,
          headers: {
            'R_PAGE_NAME': pageName,
            'R_TRACE_ID': $application.variables.traceIdDisplay || null,
            'R_USER_NAME': user
          }
        });

        if (!response.ok) {
          const errMsg =
            (response.body && (response.body.detail || response.body.message)) ||
            (typeof response.body === 'string' ? response.body : null) ||
            response.statusText ||
            'API Error';
          throw new Error(errMsg);
        }

        await Actions.fireNotificationEvent(context, {
          summary: 'Settings Saved Successfully',
          severity: 'confirmation',
          type: 'confirmation',
          displayMode: 'transient'
        });
      } catch (error) {
        const errMessage =
          (error && error.message) ||
          (error && error.body && (error.body.detail || error.body.message)) ||
          (error && typeof error.body === 'string' ? error.body : null) ||
          JSON.stringify(error);

        try {
          await Actions.callRest(context, {
            endpoint: 'PDSCBUDetails/postPDSCOrclRestApi',
            headers: {
              'R_PAGE_NAME': pageName,
              'R_TRACE_ID': $application.variables.traceIdDisplay || null,
              'R_USER_NAME': user
            },
            body: {
              'p_api_name': storeApiName,
              'p_debug_message': errMessage
            }
          });
        } catch (logErr) {
          /* best-effort logging only */
        }

        await Actions.fireNotificationEvent(context, {
          summary: 'ERROR',
          message: errMessage,
          severity: 'error',
          type: 'error',
          displayMode: 'persist'
        });
      }
    }
  }

  return SaveChain;
});
