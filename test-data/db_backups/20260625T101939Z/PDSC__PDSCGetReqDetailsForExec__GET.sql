-- module=PDSC template=PDSCGetReqDetailsForExec method=GET source_type=json/collection items_per_page=250
-- captured 20260625T101939Z

--select RPRD.REQ_ID,RPRD.EXECUTE_ID,RPRD.PLAN_ID,RPRD.item_number,RPRD.quantity,RPRD.Need_by_date,
--RPRD.error_details,RPRD.REQUISITION_HEADER_ID,RPRD.oracle_requisition_line_id, requisition_dist_id,
--RPRD.Requisition_number,Planned_qty,remaining_qty,total_ordered_quantity,
--nvl((select distinct DOCUMENT_STATUS from RITE_PDSC_ORACLE_REQ_DETAILS where requisition_number=RPRD.requisition_number),RPRD.status) status,preparer,destination_org destinationorgname, requester
--from  
--RITE_PDSC_REQ_DETAILS RPRD
--where execute_id = :p_execute_id
--order by RPRD.REQ_ID

SELECT   rprd.req_id,
         rprd.execute_id,
         rprd.plan_id,
         rprd.item_number,
         rprd.quantity,
         rprd.need_by_date,
         rprd.error_details,
         rprd.requisition_header_id,
         rprd.oracle_requisition_line_id,
         requisition_dist_id,
         rprd.requisition_number,
         planned_qty,
         remaining_qty,
         total_ordered_quantity,
         NVL(
           (
             SELECT   DISTINCT document_status
             FROM     rite_pdsc_oracle_req_details
             WHERE    requisition_number = rprd.requisition_number
           ),
           rprd.status
         ) status,
         preparer,
         destination_org destinationorgname,
         requester
FROM     rite_pdsc_req_details rprd
WHERE    execute_id = :p_execute_id
ORDER BY rprd.req_id
