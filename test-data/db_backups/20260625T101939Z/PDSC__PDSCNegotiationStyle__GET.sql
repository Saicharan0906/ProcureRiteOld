-- module=PDSC template=PDSCNegotiationStyle method=GET source_type=json/collection items_per_page=25
-- captured 20260625T101939Z

SELECT DISTINCT STYLE_NAME FROM RITE_PDSC_NEGOTIATION_TEMPLATES
order by style_name
