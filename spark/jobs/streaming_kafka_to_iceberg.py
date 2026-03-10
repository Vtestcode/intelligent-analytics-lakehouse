from pyspark.sql import SparkSession
from pyspark.sql.functions import col, from_json, to_timestamp, current_timestamp, window, sum as _sum, avg as _avg, count as _count, when
from pyspark.sql.types import StructType, StructField, StringType, IntegerType
schema = StructType([
    StructField('event_id', StringType(), False),
    StructField('event_type', StringType(), True),
    StructField('customer_id', IntegerType(), True),
    StructField('session_id', StringType(), True),
    StructField('model_name', StringType(), True),
    StructField('channel', StringType(), True),
    StructField('event_ts', StringType(), True),
    StructField('prompt_chars', IntegerType(), True),
    StructField('response_chars', IntegerType(), True),
    StructField('tokens_in', IntegerType(), True),
    StructField('tokens_out', IntegerType(), True),
    StructField('latency_ms', IntegerType(), True),
    StructField('status', StringType(), True),
    StructField('error_code', StringType(), True),
])

def create_spark():
    return (SparkSession.builder.appName('streaming-kafka-to-iceberg')
        .config('spark.sql.extensions', 'org.apache.iceberg.spark.extensions.IcebergSparkSessionExtensions')
        .config('spark.sql.catalog.local', 'org.apache.iceberg.spark.SparkCatalog')
        .config('spark.sql.catalog.local.type', 'hadoop')
        .config('spark.sql.catalog.local.warehouse', '/warehouse')
        .getOrCreate())

def main():
    spark = create_spark()
    spark.sql('CREATE NAMESPACE IF NOT EXISTS local.bronze')
    spark.sql('CREATE NAMESPACE IF NOT EXISTS local.silver')
    spark.sql('CREATE NAMESPACE IF NOT EXISTS local.gold')
    raw = (spark.readStream.format('kafka').option('kafka.bootstrap.servers', 'kafka:9092').option('subscribe', 'aiops_events').option('startingOffsets', 'earliest').load())
    parsed = (raw.selectExpr('CAST(value AS STRING) AS json_string').select(from_json(col('json_string'), schema).alias('data')).select('data.*').withColumn('event_ts', to_timestamp(col('event_ts'))).withColumn('ingest_ts', current_timestamp()))
    bronze_query = (parsed.writeStream.format('iceberg').outputMode('append').option('checkpointLocation', '/warehouse/checkpoints/bronze_aiops_events').trigger(availableNow=True).toTable('local.bronze.aiops_events'))
    silver = parsed.dropDuplicates(['event_id']).withColumn('is_error', when(col('status') == 'error', 1).otherwise(0))
    silver_query = (silver.writeStream.format('iceberg').outputMode('append').option('checkpointLocation', '/warehouse/checkpoints/silver_aiops_events').trigger(availableNow=True).toTable('local.silver.aiops_events_clean'))
    gold = (silver.groupBy(window(col('event_ts'), '1 day').alias('w'), col('model_name')).agg(_count('event_id').alias('total_calls'), _sum('tokens_in').alias('total_tokens_in'), _sum('tokens_out').alias('total_tokens_out'), _avg('latency_ms').alias('avg_latency_ms'), _sum('is_error').alias('error_events')).select(col('w.start').alias('metric_date'), col('model_name'), col('total_calls'), col('total_tokens_in'), col('total_tokens_out'), col('avg_latency_ms'), col('error_events')))
    gold_query = (gold.writeStream.format('iceberg').outputMode('complete').option('checkpointLocation', '/warehouse/checkpoints/gold_aiops_model_metrics').trigger(availableNow=True).toTable('local.gold.aiops_model_metrics'))
    bronze_query.awaitTermination(); silver_query.awaitTermination(); gold_query.awaitTermination(); spark.stop()

if __name__ == '__main__':
    main()
