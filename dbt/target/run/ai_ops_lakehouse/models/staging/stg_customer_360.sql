
  create view "serving"."public"."stg_customer_360__dbt_tmp"
    
    
  as (
    select customer_id, customer_name, segment, total_orders, total_revenue, total_tickets from public.mart_customer_360
  );