
  create view "serving"."public"."stg_model_performance__dbt_tmp"
    
    
  as (
    select model_name, total_calls, avg_latency_ms, error_rate_pct from public.mart_model_performance
  );