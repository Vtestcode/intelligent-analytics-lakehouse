
  create view "serving"."public"."stg_ai_ops_daily__dbt_tmp"
    
    
  as (
    select metric_date, total_events, error_events, avg_latency_ms, total_tokens_in, total_tokens_out from public.mart_ai_ops_daily
  );