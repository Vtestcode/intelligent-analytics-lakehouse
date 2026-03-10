import os
import pandas as pd
import streamlit as st
from sqlalchemy import create_engine
st.set_page_config(page_title='AI Ops Lakehouse Dashboard', layout='wide')
POSTGRES_URL = f"postgresql+psycopg2://{os.getenv('POSTGRES_USER', 'serving_user')}:{os.getenv('POSTGRES_PASSWORD', 'serving_pass')}@{os.getenv('POSTGRES_HOST', 'postgres')}:{os.getenv('POSTGRES_PORT', '5432')}/{os.getenv('POSTGRES_DB', 'serving')}"
@st.cache_data
def load_data():
    engine = create_engine(POSTGRES_URL)
    customer_360 = pd.read_sql('select * from mart_customer_360', engine)
    ai_ops_daily = pd.read_sql('select * from mart_ai_ops_daily', engine)
    model_perf = pd.read_sql('select * from mart_model_performance', engine)
    return customer_360, ai_ops_daily, model_perf
st.title('AI Operations and Customer Analytics Lakehouse')
st.caption('Serving layer visualizations from PostgreSQL marts')
customer_360, ai_ops_daily, model_perf = load_data()
k1, k2, k3, k4 = st.columns(4)
k1.metric('Customers', int(customer_360['customer_id'].nunique()) if not customer_360.empty else 0)
k2.metric('Revenue', f"${customer_360['total_revenue'].sum():,.2f}" if not customer_360.empty else '$0')
k3.metric('Events', int(ai_ops_daily['total_events'].sum()) if not ai_ops_daily.empty else 0)
k4.metric('Errors', int(ai_ops_daily['error_events'].sum()) if not ai_ops_daily.empty else 0)
st.subheader('Customer 360'); st.dataframe(customer_360, use_container_width=True)
st.subheader('AI Ops Daily'); st.line_chart(ai_ops_daily.set_index('metric_date')[[ 'avg_latency_ms', 'total_events', 'error_events' ]])
st.subheader('Model Performance'); st.bar_chart(model_perf.set_index('model_name')[[ 'total_calls', 'avg_latency_ms', 'error_rate_pct' ]]); st.dataframe(model_perf, use_container_width=True)
