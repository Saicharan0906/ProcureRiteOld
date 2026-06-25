-- module=PDSC template=PDSCCommunicationLog method=GET source_type=json/collection items_per_page=25
-- captured 20260625T101939Z

select EXPEDITE_WORKBENCH_ID   ,
EXECUTE_ID              ,
EMAIL_TO                ,
EMAIL_CC                ,
BODY              ,
EMAIL_ATTACHMENT        ,
COMM_LOG_ID             ,
to_char(creation_date,'DD-MM-RRRR HH:MI:SS') CREATION_DATE           ,
LAST_UPDATE_DATE        ,
CREATED_BY              ,
LAST_UPDATED_BY         ,
SUBJECT                 ,
COMMUNICATION_METHOD     from rite_pdsc_communication_log
where EXPEDITE_WORKBENCH_ID = NVL(:P_EXPEDITE_WORKBENCH_ID,EXPEDITE_WORKBENCH_ID)
order by COMM_LOG_ID DESC
