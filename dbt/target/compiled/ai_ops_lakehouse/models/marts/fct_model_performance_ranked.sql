select model_name, total_calls, avg_latency_ms, error_rate_pct, dense_rank() over (order by total_calls desc) as usage_rank
from "serving"."public"."stg_model_performance"