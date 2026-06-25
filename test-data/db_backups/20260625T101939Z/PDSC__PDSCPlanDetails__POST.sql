-- module=PDSC template=PDSCPlanDetails method=POST source_type=plsql/block items_per_page=0
-- captured 20260625T101939Z

--Declare
--l_json_response VARCHAR2(32767);
/*
begin
test_veera_proc('Begin-');
pdsc_populate_plan_details (
p_line_number => :line_number ,
p_task_number  =>:task_number ,
p_task_name	 =>:task_name ,
p_expenditure_type  =>:expenditure_type ,
p_line_type  =>:line_type ,
p_item_number  =>:item_number ,
p_item_desc  => :item_desc, 
p_item_category  =>:item_category ,
p_planned_start_date => :planned_start_date ,
p_planned_finish_date	  =>:planned_finish_date  ,
p_status  =>:status ,
p_buyer	  =>:buyer ,
p_acquisition_strategy_objective  => :acquisition_strategy_objective,
p_planned_quantity  => :planned_quantity,
p_planned_cost  => :planned_cost,
p_project_number  => :project_number,
--p_plan_status => :plan_status,
p_plan_id =>:plan_id,
p_uom => :uom,
p_isNew => :isNew,
p_inv_org_name => :inv_org_name,
p_supplier => :supplier,
p_negotiation => :negotiation,
p_user => :user_name,
p_currency_code =>:currency_code,
p_critical_flag => :critical_flag,
p_RequestedDeliveryDate => :requested_delivery_date,
p_destination_type => :destination_type,
p_organization_code =>:organization_code,
--p_business_unit=>: business_unit,
p_supplier_email_add => :supplier_email_address,
p_task_id  => :task_id,
p_expenditure_type_id => :expenditure_type_id ,
p_inventory_org_id => :inventory_org_id,
p_tag_number =>:tag_number,
p_enable_expediting =>:enable_expediting,
p_business_unit_name  =>:business_unit_name,
p_business_unit_id =>:business_unit_id,
p_project_owning_org =>:project_owning_org
);
EXCEPTION
WHEN OTHERS THEN
HTP.PRN('{"status":"error","message":"' || SQLERRM || '"}');
test_veera_proc('Error in Plan '||SQLERRM);
end;
*/

DECLARE
    v_num_session_id VARCHAR2(100);
    v_chr_page_name  VARCHAR2(100);
    v_chr_user_name  VARCHAR2(100);
    v_debugmsg       CLOB;
BEGIN

    v_num_session_id := OWA_UTIL.get_cgi_env('R_TRACE_ID');
    v_chr_page_name  := OWA_UTIL.get_cgi_env('R_PAGE_NAME');
    v_chr_user_name  := OWA_UTIL.get_cgi_env('R_USER_NAME');

    v_debugmsg :=
      'line_number=' || :line_number || ', '
    || 'task_number=' || :task_number || ', '
    || 'task_name=' || :task_name || ', '
    || 'expenditure_type=' || :expenditure_type || ', '
    || 'line_type=' || :line_type || ', '
    || 'item_number=' || :item_number || ', '
    || 'item_desc=' || :item_desc || ', '
    || 'item_category=' || :item_category || ', '
    || 'planned_start_date=' || :planned_start_date || ', '
    || 'planned_finish_date=' || :planned_finish_date || ', '
    || 'status=' || :status || ', '
    || 'buyer=' || :buyer || ', '
    || 'acquisition_strategy_objective=' || :acquisition_strategy_objective || ', '
    || 'planned_quantity=' || :planned_quantity || ', '
    || 'planned_cost=' || :planned_cost || ', '
    || 'project_number=' || :project_number || ', '
    || 'plan_id=' || :plan_id || ', '
    || 'uom=' || :uom || ', '
    || 'isNew=' || :isNew || ', '
    || 'inv_org_name=' || :inv_org_name || ', '
    || 'supplier=' || :supplier || ', '
    || 'negotiation=' || :negotiation || ', '
    || 'user_name=' || :user_name || ', '
    || 'currency_code=' || :currency_code || ', '
    || 'critical_flag=' || :critical_flag || ', '
    || 'requested_delivery_date=' || :requested_delivery_date || ', '
    || 'destination_type=' || :destination_type || ', '
    || 'organization_code=' || :organization_code || ', '
    || 'supplier_email_address=' || :supplier_email_address || ', '
    || 'task_id=' || :task_id || ', '
    || 'expenditure_type_id=' || :expenditure_type_id || ', '
    || 'inventory_org_id=' || :inventory_org_id || ', '
    || 'tag_number=' || :tag_number || ', '
    || 'enable_expediting=' || :enable_expediting || ', '
    || 'business_unit_name=' || :business_unit_name || ', '
    || 'business_unit_id=' || :business_unit_id || ', '
    || 'project_owning_org=' || :project_owning_org;


    IF v_num_session_id IS NOT NULL THEN
        RITE_DEBUG_MESSAGES_PKG.RITE_LOG_DEBUG_MESSAGE(
            p_session_id      => v_num_session_id,
            p_user_id         => v_chr_user_name,
            p_page_name       => v_chr_page_name,
            p_api_name        => 'ORDS-PDSCPlanDetails',
            p_procedure_name  => 'pdsc_populate_plan_details',
            p_severity_level  => 'INFO',
            p_debug_message   => v_debugmsg,
            p_error_code      => NULL,
            p_error_details   => NULL,
            p_application     => 'ProcureRite',
            p_record_source   => 'ORDS',
            p_environment     => NULL,
            p_request_id      => NULL,
            p_created_by      => v_chr_user_name
        );
    END IF;

    pdsc_populate_plan_details (
p_line_number => :line_number ,
p_task_number  =>:task_number ,
p_task_name	 =>:task_name ,
p_expenditure_type  =>:expenditure_type ,
p_line_type  =>:line_type ,
p_item_number  =>:item_number ,
p_item_desc  => :item_desc, 
p_item_category  =>:item_category ,
p_planned_start_date => :planned_start_date ,
p_planned_finish_date	  =>:planned_finish_date  ,
p_status  =>:status ,
p_buyer	  =>:buyer ,
p_acquisition_strategy_objective  => :acquisition_strategy_objective,
p_planned_quantity  => :planned_quantity,
p_planned_cost  => :planned_cost,
p_project_number  => :project_number,
--p_plan_status => :plan_status,
p_plan_id =>:plan_id,
p_uom => :uom,
p_isNew => :isNew,
p_inv_org_name => :inv_org_name,
p_supplier => :supplier,
p_negotiation => :negotiation,
p_user => :user_name,
p_currency_code =>:currency_code,
p_critical_flag => :critical_flag,
p_RequestedDeliveryDate => :requested_delivery_date,
p_destination_type => :destination_type,
p_organization_code =>:organization_code,
--p_business_unit=>: business_unit,
p_supplier_email_add => :supplier_email_address,
p_task_id  => :task_id,
p_expenditure_type_id => :expenditure_type_id ,
p_inventory_org_id => :inventory_org_id,
p_tag_number =>:tag_number,
p_enable_expediting =>:enable_expediting,
p_business_unit_name  =>:business_unit_name,
p_business_unit_id =>:business_unit_id,
p_project_owning_org =>:project_owning_org
);

    OWA_UTIL.STATUS_LINE(200, NULL, FALSE);
    OWA_UTIL.MIME_HEADER('application/json', FALSE);
    OWA_UTIL.HTTP_HEADER_CLOSE;

    HTP.PRN('{"status":"success"}');

EXCEPTION
    WHEN OTHERS THEN
        IF v_num_session_id IS NOT NULL THEN
    RITE_DEBUG_MESSAGES_PKG.RITE_LOG_DEBUG_MESSAGE(
        p_session_id      => v_num_session_id,
        p_user_id         => v_chr_user_name,
        p_page_name       => v_chr_page_name,
        p_api_name        => 'ORDS-PDSCPlanDetails',
        p_procedure_name  => 'pdsc_populate_plan_details',
        p_severity_level  => 'ERROR',
        p_debug_message   => v_debugmsg,
        p_error_code      => SQLCODE,
        p_error_details   => SQLERRM,
        p_application     => 'ProcureRite',
        p_record_source   => 'ORDS',
        p_environment     => NULL,   
        p_request_id      => NULL,   
        p_created_by      => v_chr_user_name
    );
END IF;
        OWA_UTIL.STATUS_LINE(500, NULL, FALSE);
        OWA_UTIL.MIME_HEADER('application/json', FALSE);
        OWA_UTIL.HTTP_HEADER_CLOSE;

        HTP.PRN(
          '{"status":"error","code":"' || SQLCODE ||
          '","message":"' || SQLERRM || '"}'
        );
END;
