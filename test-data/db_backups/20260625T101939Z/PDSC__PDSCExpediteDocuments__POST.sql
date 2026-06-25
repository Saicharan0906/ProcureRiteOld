-- module=PDSC template=PDSCExpediteDocuments method=POST source_type=plsql/block items_per_page=0
-- captured 20260625T101939Z

BEGIN
NULL;
EXCEPTION
 WHEN OTHERS THEN
HTP.PRN('{"status":"error","message":"' || SQLERRM || '"}');
END;
