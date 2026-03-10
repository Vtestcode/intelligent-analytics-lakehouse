
  
    

  create  table "serving"."public"."fct_model_performance_ranked__dbt_tmp"
  
  
    as
  
  (
    select model_name, total_calls, avg_latency_ms, error_rate_pct, dense_rank() over (order by total_calls desc) as usage_rank
from "serving"."public"."stg_model_performance"
  );
  