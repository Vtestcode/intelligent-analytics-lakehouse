
  
    

  create  table "serving"."public"."fct_ai_ops_health__dbt_tmp"
  
  
    as
  
  (
    select metric_date, total_events, error_events, round((error_events::numeric / nullif(total_events, 0)) * 100, 2) as error_rate_pct, avg_latency_ms, total_tokens_in, total_tokens_out
from "serving"."public"."stg_ai_ops_daily"
  );
  