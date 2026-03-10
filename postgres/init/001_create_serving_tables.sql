CREATE TABLE IF NOT EXISTS mart_customer_360 (
    customer_id INT,
    customer_name VARCHAR(255),
    segment VARCHAR(50),
    total_orders INT,
    total_revenue NUMERIC(12,2),
    total_tickets INT
);
CREATE TABLE IF NOT EXISTS mart_ai_ops_daily (
    metric_date DATE,
    total_events INT,
    error_events INT,
    avg_latency_ms NUMERIC(12,2),
    total_tokens_in INT,
    total_tokens_out INT
);
CREATE TABLE IF NOT EXISTS mart_model_performance (
    model_name VARCHAR(100),
    total_calls INT,
    avg_latency_ms NUMERIC(12,2),
    error_rate_pct NUMERIC(8,2)
);
