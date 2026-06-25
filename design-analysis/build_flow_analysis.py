# -*- coding: utf-8 -*-
"""End-to-end analysis of how ProcureRite works today: the transaction lifecycle
and where every Fusion-generated ID is stored - with the new-design equivalent.
Verified against the live PDSC schema."""

OUT = r"C:/Users/SaicharanVadlakonda/Downloads/ProcureRite_Flow_Analysis.html"

# ----- lifecycle flow (as-is) -----
FLOW = """flowchart TB
  PL["1 - Plan line<br/>RITE_PDSC_PLAN_DETAILS<br/>(project, task, item, qty, cost)"]
  PL -->|"Ready for Procurement"| EX["2 - Execution row<br/>RITE_PDSC_EXECUTE_DETAILS<br/>EXECUTE_ID generated (app)"]

  EX -->|"Create Requisition<br/>POST purchaseRequisitions"| RQ{{"Fusion generates<br/>RequisitionNumber + HeaderId"}}
  RQ -->|"link saved"| RQS["EXECUTE_DETAILS.PURCHASE_REQUISITION"]
  RQ -->|"full copy via OIC Refresh ERP"| RQT[("RITE_PDSC_ORACLE_REQ_DETAILS<br/>REQUISITION_NUMBER, REQUISITION_HEADER_ID, LINE_ID")]

  EX -->|"Create PO<br/>POST draftPurchaseOrders + submit"| PO{{"Fusion generates<br/>OrderNumber + POHeaderId + POLineId"}}
  PO -->|"link saved"| POS["EXECUTE_DETAILS.PURCHASE_ORDER"]
  PO -->|"full copy via OIC Refresh ERP"| POT[("RITE_PDSC_ORACLE_PO_DETAILS<br/>PO_NUMBER, PO_HEADER_ID, PO_LINE_ID")]

  EX -->|"Negotiation / RFQ<br/>POST supplierNegotiations"| NG{{"Fusion generates<br/>AuctionHeaderId"}}
  NG -->|"link saved"| NGS["EXECUTE_DETAILS.NEGOTIATION + NEGOTIATION_HDR_ID"]

  POT --> EXP["3 - Expedite<br/>RITE_PDSC_EXPEDITE_WORKBENCH (via EXECUTE_ID)<br/>+ PO_ADDITIONAL_ACTIONS.PO_HEADER_ID<br/>+ COMMUNICATION_LOG"]

  EX -->|"Create Receipt<br/>POST receivingReceiptRequests"| RC{{"Fusion generates<br/>ReceiptNumber + TransactionId"}}
  RC -->|"link saved"| RCS["EXECUTE_DETAILS.RECEIPT"]
  RC -->|"full copy via OIC Refresh ERP"| RCT[("RITE_PDSC_ORACLE_REC_DETAILS<br/>RECEIPT_NUM, TRANSACTION_ID, PO_HEADER_ID")]

  POT --> TRK["4 - Cost & Delivery Trackers<br/>read RITE_PDSC_ORACLE_PO_DETAILS"]

  classDef gen fill:#F7ECDD,stroke:#9A5200,color:#26323c;
  classDef link fill:#E3ECF7,stroke:#1A4F8A,color:#26323c;
  classDef copy fill:#FDECEC,stroke:#A33A3A,color:#26323c;
  classDef app fill:#E3F1E8,stroke:#15683A,color:#26323c;
  class RQ,PO,NG,RC gen;
  class RQS,POS,NGS,RCS link;
  class RQT,POT,RCT copy;
  class PL,EX,EXP app;
"""

# ----- ID storage map -----
IDMAP = [
    ("Requisition", "POST fscmRestApi/.../purchaseRequisitions (+ submitRequisition)",
     "RequisitionNumber, RequisitionHeaderId, RequisitionLineId",
     "EXECUTE_DETAILS.PURCHASE_REQUISITION (number)  +  ORACLE_REQ_DETAILS (full copy via OIC)",
     "PR_EXECUTION.requisition_number (key only); details read live"),
    ("Purchase Order", "POST fscmRestApi/.../draftPurchaseOrders (+ action/submit)",
     "OrderNumber, POHeaderId, POLineId",
     "EXECUTE_DETAILS.PURCHASE_ORDER (number)  +  ORACLE_PO_DETAILS (full copy via OIC)",
     "PR_EXECUTION.po_header_id + po_number (key only); details read live"),
    ("Negotiation / RFQ", "POST fscmRestApi/.../supplierNegotiations (CreateNegotiationFromTemplate)",
     "AuctionHeaderId (negotiation id)",
     "EXECUTE_DETAILS.NEGOTIATION + NEGOTIATION_HDR_ID",
     "PR_EXECUTION.negotiation_id (key only); details read live"),
    ("Receipt", "POST fscmRestApi/.../receivingReceiptRequests",
     "ReceiptNumber, TransactionId",
     "EXECUTE_DETAILS.RECEIPT (number)  +  ORACLE_REC_DETAILS (full copy via OIC)",
     "PR_EXECUTION.receipt_number (key only); details read live"),
    ("Item (PIM)", "POST fscmRestApi/.../itemsV2",
     "InventoryItemId, ItemNumber",
     "Created in Fusion PIM; logged via PDSCCreateItem; later appears in RITE_PDSC_EGP_ITEMS (BIP)",
     "Created in Fusion PIM; item picked live via itemsV2 (q=)"),
    ("Expedite line", "(app action) POST PDSCExpediteWorkbench",
     "EXPEDITE_WORKBENCH_ID (app)",
     "RITE_PDSC_EXPEDITE_WORKBENCH (links to EXECUTE_ID)",
     "PR_EXPEDITE.expedite_id (PK) FK-> PR_EXECUTION"),
    ("PO Activity", "(app action) POST PDSCPOAdditonalDetails",
     "PO_ADD_ID (app)",
     "RITE_PDSC_PO_ADDITIONAL_ACTIONS (PO_HEADER_ID, EXPEDITE_WORKBENCH_ID)",
     "PR_PO_ACTIVITY.activity_id (PK) FK-> PR_EXPEDITE"),
]

# ----- step-by-step -----
STEPS = [
    ("1. Plan", "PM builds plan lines vs WBS; marks Ready for Procurement.",
     "ORDS PDSCPlanDetails (write)", "RITE_PDSC_PLAN_DETAILS (app data)"),
    ("2. Execute - PR", "Buyer raises a Purchase Requisition for ready lines.",
     "Fusion purchaseRequisitions (live) + ORDS PDSCGetReqDetailsForExec",
     "Number -> EXECUTE_DETAILS.PURCHASE_REQUISITION"),
    ("3. Execute - PO", "Convert requisition to a Purchase Order.",
     "Fusion draftPurchaseOrders (live) + ORDS PDSCGetPODetailsForExec",
     "Number -> EXECUTE_DETAILS.PURCHASE_ORDER"),
    ("4. Execute - RFQ", "Optionally run a supplier negotiation first.",
     "Fusion supplierNegotiations (live)",
     "Id -> EXECUTE_DETAILS.NEGOTIATION / NEGOTIATION_HDR_ID"),
    ("5. Refresh ERP", "Pull live req/PO/receipt status back into ATP.",
     "OIC PDSC_REQ_PO_REC_DETAILS (sync)",
     "Writes ORACLE_REQ/PO/REC_DETAILS tables"),
    ("6. Expedite", "Chase supplier: email, documents, PO activities, hold/release.",
     "ORDS PDSCExpediteWorkbench/CommunicationLog/POAdditonalDetails; Fusion PO hold (live); OIC sendmail",
     "EXPEDITE_WORKBENCH + children (app data)"),
    ("7. Receive", "Record goods receipt; updates Oracle Inventory.",
     "Fusion receivingReceiptRequests (live)",
     "Number -> EXECUTE_DETAILS.RECEIPT; copy in ORACLE_REC_DETAILS"),
    ("8. Track", "Cost & Delivery dashboards; Change History audit.",
     "ORDS PDSCCostTracker / PDSCDeliveryTracker / PDSCPlanDetailsAuditLog (read)",
     "Reads ORACLE_PO_DETAILS + plan/audit tables"),
]


def rows_html(data, cls=None):
    out = ""
    for r in data:
        tds = "".join("<td>%s</td>" % c for c in r)
        out += "<tr>%s</tr>" % tds
    return out


idrows = "".join(
    '<tr><td class="tn">%s</td><td class="rest">%s</td><td>%s</td><td class="cur">%s</td><td class="new">%s</td></tr>' % r
    for r in IDMAP)
steprows = "".join(
    '<tr><td class="tn">%s</td><td>%s</td><td class="rest">%s</td><td>%s</td></tr>' % r
    for r in STEPS)

html = """<!doctype html><html><head><meta charset="utf-8">
<title>ProcureRite - how it works today (flow & ID storage)</title>
<script src="https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.min.js"></script>
<style>
 body{font-family:Segoe UI,Arial,sans-serif;margin:0;background:#f2f5f6;color:#26323c}
 header{background:#2E4D4F;color:#fff;padding:12px 18px}
 header h1{margin:0;font-size:18px} header p{margin:5px 0 0;font-size:12.5px;color:#d7e3e5;max-width:1150px}
 #bar{padding:8px 18px;background:#fff;border-bottom:1px solid #d9dee3}
 button{background:#2E4D4F;color:#fff;border:0;border-radius:5px;padding:6px 12px;margin-right:6px;cursor:pointer}
 #wrap{overflow:auto;max-height:66vh;border-bottom:2px solid #2E4D4F}
 #dia{transform-origin:0 0;padding:18px}
 .leg{font-size:12px;color:#26323c;padding:6px 18px;background:#fff}
 .chip{display:inline-block;border-radius:4px;padding:1px 7px;margin-right:8px;font-size:11px;font-weight:bold}
 .c1{background:#F7ECDD;border:1px solid #9A5200} .c2{background:#E3ECF7;border:1px solid #1A4F8A}
 .c3{background:#FDECEC;border:1px solid #A33A3A} .c4{background:#E3F1E8;border:1px solid #15683A}
 section{padding:14px 22px}
 h2{color:#2E4D4F;margin:6px 0} h3{color:#2E4D4F;border-left:4px solid #2E4D4F;padding-left:8px;margin-top:18px}
 table{border-collapse:collapse;width:100%;font-size:12.5px;background:#fff}
 th{background:#2E4D4F;color:#fff;text-align:left;padding:6px 9px}
 td{border:1px solid #d9dee3;padding:6px 9px;vertical-align:top}
 td.tn{font-weight:bold;white-space:nowrap}
 td.rest{font-family:Consolas,monospace;color:#15683A;font-size:11.5px}
 td.cur{background:#fdf3f3} td.new{background:#eef6f0;color:#15683A;font-family:Consolas,monospace;font-size:11.5px}
</style></head><body>
<header><h1>ProcureRite &mdash; how it works today: transaction flow &amp; where every ID is stored</h1>
<p>Follows the full lifecycle (Plan &rarr; Requisition &rarr; PO &rarr; Negotiation &rarr; Expedite &rarr; Receive &rarr; Track).
For each step it shows what Oracle Fusion generates, where ProcureRite saves that ID today, and what it should save in the new direct-REST design.
Verified against the live PDSC schema.</p></header>
<div id="bar">
 <button onclick="z(0.1)">Zoom +</button><button onclick="z(-0.1)">Zoom &minus;</button><button onclick="r()">Reset</button>
</div>
<div class="leg">
 <span class="chip c4">app row (ProcureRite)</span>
 <span class="chip c1">Fusion generates the ID</span>
 <span class="chip c2">link saved on EXECUTE_DETAILS</span>
 <span class="chip c3">full copy in ATP (via OIC sync)</span>
</div>
<div id="wrap"><div id="dia"><pre class="mermaid">
__FLOW__
</pre></div></div>

<section>
 <h2>Where each generated ID is stored</h2>
 <table><tr><th>Object</th><th>Fusion REST call</th><th>Fusion generates</th><th>Saved today (as-is)</th><th>New design (key only)</th></tr>
 __IDROWS__</table>

 <h3>Step-by-step (what happens & which system)</h3>
 <table><tr><th>Step</th><th>What happens</th><th>Service(s)</th><th>Where data lands</th></tr>
 __STEPROWS__</table>

 <h3>Key findings</h3>
 <table><tr><th>Finding</th><th>Detail</th></tr>
 <tr><td>IDs are stored twice</td><td>The PR/PO/Receipt number is saved as a <b>link</b> on RITE_PDSC_EXECUTE_DETAILS, and the <b>full record is copied</b> into RITE_PDSC_ORACLE_* by the OIC Refresh-ERP sync. Two places to keep in step.</td></tr>
 <tr><td>The copy can be stale</td><td>ORACLE_REQ/PO/REC_DETAILS only updates when the OIC sync runs - so screens can show old status until 'Refresh ERP'.</td></tr>
 <tr><td>No keys on app tables</td><td>EXECUTE_DETAILS / EXPEDITE_WORKBENCH have no primary key and there are 0 foreign keys in the whole schema.</td></tr>
 <tr><td>Expedite links via EXECUTE_ID</td><td>Expedite Workbench has no PO column; it reaches the PO through EXECUTE_ID &rarr; EXECUTE_DETAILS.PURCHASE_ORDER. PO Activities store PO_HEADER_ID directly.</td></tr>
 <tr><td>New design fix</td><td>Store only the Oracle <b>key</b> (requisition_number / po_header_id / receipt_number) on PR_EXECUTION, drop the ORACLE_* copies, and read details <b>live</b> via Fusion REST. Add PK/FK.</td></tr>
 </table>
</section>
<script>
 mermaid.initialize({startOnLoad:true, flowchart:{useMaxWidth:false}});
 let s=1; const d=document.getElementById('dia');
 function z(x){s=Math.max(0.3,s+x); d.style.transform='scale('+s+')';}
 function r(){s=1; d.style.transform='scale(1)';}
</script></body></html>"""
html = (html.replace("__FLOW__", FLOW).replace("__IDROWS__", idrows).replace("__STEPROWS__", steprows))
open(OUT, "w", encoding="utf-8").write(html)
print("SAVED:", OUT)
