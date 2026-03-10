#!/usr/bin/env bash
set -euo pipefail
cp .env.example .env || true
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
