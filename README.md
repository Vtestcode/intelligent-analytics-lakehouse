# AI Operations and Customer Analytics Lakehouse

Batch and streaming lakehouse project for local execution with Docker Compose.

## Includes
- MySQL raw landing + audit
- Kafka streaming transport
- Spark batch and Structured Streaming jobs
- Apache Iceberg Bronze, Silver, Gold tables
- PostgreSQL serving marts
- dbt models and tests
- Great Expectations validations
- Airflow orchestration
- Streamlit dashboard
- Prometheus monitoring
- Sample batch CSVs and streaming JSON events

## Commands

### PowerShell
```powershell
Copy-Item .env.example .env
New-Item -ItemType Directory -Force -Path airflow/logs, airflow/plugins, warehouse
docker compose up -d --build
docker compose exec kafka kafka-topics --bootstrap-server kafka:9092 --create --if-not-exists --topic aiops_events --partitions 1 --replication-factor 1
docker compose exec airflow-webserver python /opt/project/scripts/load_batch_to_mysql.py
docker compose exec airflow-webserver python /opt/project/scripts/run_gx_validations.py
docker compose exec spark-submit /opt/spark/bin/spark-submit --master spark://spark-master:7077 --packages org.apache.iceberg:iceberg-spark-runtime-3.5_2.12:1.5.2,org.apache.spark:spark-sql-kafka-0-10_2.12:3.5.1,mysql:mysql-connector-java:8.0.33,org.postgresql:postgresql:42.7.4 --conf spark.sql.extensions=org.apache.iceberg.spark.extensions.IcebergSparkSessionExtensions --conf spark.sql.catalog.local=org.apache.iceberg.spark.SparkCatalog --conf spark.sql.catalog.local.type=hadoop --conf spark.sql.catalog.local.warehouse=/warehouse /opt/spark/jobs/batch_ingest_to_iceberg.py
docker compose exec airflow-webserver python /opt/project/scripts/produce_streaming_events.py
docker compose exec spark-submit /opt/spark/bin/spark-submit --master spark://spark-master:7077 --packages org.apache.iceberg:iceberg-spark-runtime-3.5_2.12:1.5.2,org.apache.spark:spark-sql-kafka-0-10_2.12:3.5.1,org.postgresql:postgresql:42.7.4 --conf spark.sql.extensions=org.apache.iceberg.spark.extensions.IcebergSparkSessionExtensions --conf spark.sql.catalog.local=org.apache.iceberg.spark.SparkCatalog --conf spark.sql.catalog.local.type=hadoop --conf spark.sql.catalog.local.warehouse=/warehouse /opt/spark/jobs/streaming_kafka_to_iceberg.py
docker compose exec airflow-webserver python /opt/project/scripts/export_gold_to_postgres.py
docker compose run --rm dbt dbt run --profiles-dir .
docker compose run --rm dbt dbt test --profiles-dir .
```

If `docker compose up` fails with `open //./pipe/dockerDesktopLinuxEngine: The system cannot find the file specified`, start Docker Desktop and wait until the engine shows as running, then retry.

If MySQL port `3306` is already in use on your machine, this project publishes the container on host port `3307` by default. The containers still talk to MySQL on `mysql:3306` internally.

### Bash
```bash
cp .env.example .env
mkdir -p airflow/logs airflow/plugins warehouse
docker compose up -d --build
docker compose exec kafka kafka-topics --bootstrap-server kafka:9092 --create --if-not-exists --topic aiops_events --partitions 1 --replication-factor 1
docker compose exec airflow-webserver python /opt/project/scripts/load_batch_to_mysql.py
docker compose exec airflow-webserver python /opt/project/scripts/run_gx_validations.py
docker compose exec spark-submit /opt/spark/bin/spark-submit --master spark://spark-master:7077 --packages org.apache.iceberg:iceberg-spark-runtime-3.5_2.12:1.5.2,org.apache.spark:spark-sql-kafka-0-10_2.12:3.5.1,mysql:mysql-connector-java:8.0.33,org.postgresql:postgresql:42.7.4 --conf spark.sql.extensions=org.apache.iceberg.spark.extensions.IcebergSparkSessionExtensions --conf spark.sql.catalog.local=org.apache.iceberg.spark.SparkCatalog --conf spark.sql.catalog.local.type=hadoop --conf spark.sql.catalog.local.warehouse=/warehouse /opt/spark/jobs/batch_ingest_to_iceberg.py
docker compose exec airflow-webserver python /opt/project/scripts/produce_streaming_events.py
docker compose exec spark-submit /opt/spark/bin/spark-submit --master spark://spark-master:7077 --packages org.apache.iceberg:iceberg-spark-runtime-3.5_2.12:1.5.2,org.apache.spark:spark-sql-kafka-0-10_2.12:3.5.1,org.postgresql:postgresql:42.7.4 --conf spark.sql.extensions=org.apache.iceberg.spark.extensions.IcebergSparkSessionExtensions --conf spark.sql.catalog.local=org.apache.iceberg.spark.SparkCatalog --conf spark.sql.catalog.local.type=hadoop --conf spark.sql.catalog.local.warehouse=/warehouse /opt/spark/jobs/streaming_kafka_to_iceberg.py
docker compose exec airflow-webserver python /opt/project/scripts/export_gold_to_postgres.py
docker compose run --rm dbt dbt run --profiles-dir .
docker compose run --rm dbt dbt test --profiles-dir .
```

## Local URLs
- Airflow: http://localhost:8088  admin/admin
- Spark UI: http://localhost:8080
- Kafka UI: http://localhost:8085
- Streamlit: http://localhost:8501
- Prometheus: http://localhost:9090

## Data flow
1. CSV files land in MySQL raw tables with audit entries.
2. Great Expectations validates raw batch data.
3. PySpark batch job reads MySQL and writes Iceberg Bronze, Silver, Gold.
4. Producer publishes AI ops telemetry events to Kafka.
5. Spark Structured Streaming consumes Kafka and writes Iceberg event Bronze, Silver, Gold metrics.
6. Gold marts are exported into PostgreSQL serving tables.
7. dbt builds reporting models and runs quality tests.
8. Streamlit reads PostgreSQL marts and shows KPI dashboards.
9. Airflow orchestrates repeatable end-to-end execution.
