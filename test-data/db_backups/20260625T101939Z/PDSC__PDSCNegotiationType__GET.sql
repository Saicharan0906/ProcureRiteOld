-- module=PDSC template=PDSCNegotiationType method=GET source_type=json/collection items_per_page=25
-- captured 20260625T101939Z

select distinct negotiation_display_name from RITE_PDSC_NEGOTIATION_TEMPLATES
order by negotiation_display_name
