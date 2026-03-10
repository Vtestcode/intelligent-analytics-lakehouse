from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.bash import BashOperator

default_args = {
    'owner': 'data-engineering',
    'depends_on_past': False,
    'email_on_failure': False,
    'email_on_retry': False,
    'retries': 1,
    'retry_delay': timedelta(minutes=2),
}

with DAG(
    dag_id='ai_ops_lakehouse_orchestration',
    default_args=default_args,
    description='End-to-end batch + streaming AI ops and customer analytics lakehouse',
    schedule_interval=None,
    start_date=datetime(2026, 3, 1),
    catchup=False,
    tags=['lakehouse', 'aiops', 'streaming', 'batch'],
) as dag:
    load_batch_to_mysql = BashOperator(task_id='load_batch_to_mysql', bash_command='python /opt/project/scripts/load_batch_to_mysql.py')
    run_gx_validations = BashOperator(task_id='run_gx_validations', bash_command='python /opt/project/scripts/run_gx_validations.py')
    run_batch_spark_job = BashOperator(task_id='run_batch_spark_job', bash_command='echo "Run batch spark-submit command from README"')
    produce_streaming_events = BashOperator(task_id='produce_streaming_events', bash_command='python /opt/project/scripts/produce_streaming_events.py')
    run_streaming_spark_job = BashOperator(task_id='run_streaming_spark_job', bash_command='echo "Run streaming spark-submit command from README"')
    export_gold_to_postgres = BashOperator(task_id='export_gold_to_postgres', bash_command='python /opt/project/scripts/export_gold_to_postgres.py')
    run_dbt = BashOperator(
        task_id='run_dbt',
        bash_command='echo "Run dbt separately with: docker compose run --rm dbt dbt run --profiles-dir . && docker compose run --rm dbt dbt test --profiles-dir ."',
    )
    load_batch_to_mysql >> run_gx_validations >> run_batch_spark_job >> produce_streaming_events >> run_streaming_spark_job >> export_gold_to_postgres >> run_dbt
