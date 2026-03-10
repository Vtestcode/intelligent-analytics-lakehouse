
  
    

  create  table "serving"."public"."fct_customer_value__dbt_tmp"
  
  
    as
  
  (
    select customer_id, customer_name, segment, total_orders, total_revenue, total_tickets,
case when total_revenue >= 500 then 'high_value' when total_revenue >= 100 then 'mid_value' else 'low_value' end as customer_value_band
from "serving"."public"."stg_customer_360"
  );
  