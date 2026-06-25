-- module=PDSC template=PDSCPlanDetails method=DELETE source_type=plsql/block items_per_page=0
-- captured 20260625T101939Z

BEGIN
DELETE FROM rite_pdsc_plan_details
WHERE plan_id= :plan_id;
EXCEPTION
WHEN OTHERS THEN
HTP.PRN('{"status":"error","message":"' || SQLERRM || '"}');
test_veera_proc('Error in Deleteing Plan '||SQLERRM);
END;
