import os
import pandas as pd
from sqlalchemy import create_engine, text
POSTGRES_URL = (
    f"postgresql+psycopg2://{os.getenv('POSTGRES_USER', 'serving_user')}:{os.getenv('POSTGRES_PASSWORD', 'serving_pass')}@{os.getenv('POSTGRES_HOST', 'postgres')}:{os.getenv('POSTGRES_PORT', '5432')}/{os.getenv('POSTGRES_DB', 'serving')}"
)

def create_demo_dataframes():
    customer_360 = pd.DataFrame([
        {"customer_id": 1001, "customer_name": "Ava Patel", "segment": "Enterprise", "total_orders": 2, "total_revenue": 398.50, "total_tickets": 1},
        {"customer_id": 1002, "customer_name": "Liam Chen", "segment": "SMB", "total_orders": 2, "total_revenue": 518.49, "total_tickets": 1},
        {"customer_id": 1003, "customer_name": "Noah Smith", "segment": "Consumer", "total_orders": 1, "total_revenue": 19.99, "total_tickets": 1},
        {"customer_id": 1004, "customer_name": "Emma Garcia", "segment": "Enterprise", "total_orders": 1, "total_revenue": 149.00, "total_tickets": 1},
        {"customer_id": 1005, "customer_name": "Sophia Johnson", "segment": "SMB", "total_orders": 1, "total_revenue": 699.00, "total_tickets": 1},
    ])
    ai_ops_daily = pd.DataFrame([
        {"metric_date": "2026-03-08", "total_events": 50, "error_events": 7, "avg_latency_ms": 1284.3, "total_tokens_in": 13880, "total_tokens_out": 31240},
    ])
    model_performance = pd.DataFrame([
        {"model_name": "gpt-4.1", "total_calls": 15, "avg_latency_ms": 1160.4, "error_rate_pct": 8.0},
        {"model_name": "gpt-4.1-mini", "total_calls": 12, "avg_latency_ms": 940.1, "error_rate_pct": 4.0},
        {"model_name": "claude-3.5-sonnet", "total_calls": 11, "avg_latency_ms": 1420.8, "error_rate_pct": 9.1},
        {"model_name": "llama-3.1-70b", "total_calls": 12, "avg_latency_ms": 1599.2, "error_rate_pct": 12.2},
    ])
    return customer_360, ai_ops_daily, model_performance

def main():
    engine = create_engine(POSTGRES_URL)
    customer_360, ai_ops_daily, model_performance = create_demo_dataframes()
    with engine.begin() as conn:
        conn.execute(text('TRUNCATE TABLE mart_customer_360'))
        conn.execute(text('TRUNCATE TABLE mart_ai_ops_daily'))
        conn.execute(text('TRUNCATE TABLE mart_model_performance'))
    customer_360.to_sql('mart_customer_360', engine, if_exists='append', index=False)
    ai_ops_daily.to_sql('mart_ai_ops_daily', engine, if_exists='append', index=False)
    model_performance.to_sql('mart_model_performance', engine, if_exists='append', index=False)
    print('Published Gold serving marts into PostgreSQL.')

if __name__ == '__main__':
    main()
