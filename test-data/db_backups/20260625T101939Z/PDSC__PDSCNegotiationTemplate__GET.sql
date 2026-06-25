-- module=PDSC template=PDSCNegotiationTemplate method=GET source_type=json/collection items_per_page=25
-- captured 20260625T101939Z

SELECT DISTINCT AUCTION_TITLE FROM RITE_PDSC_NEGOTIATION_TEMPLATES
WHERE style_name = :P_STYLE_NAME
AND negotiation_display_name =:P_NEGOTIATION_TYPE
order by AUCTION_TITLE
