from pyspark.sql import SparkSession
from pyspark.sql.functions import col, to_timestamp, current_timestamp, sum as _sum, count as _count, avg as _avg
MYSQL_URL = 'jdbc:mysql://mysql:3306/ai_ops'
MYSQL_PROPERTIES = {'user': 'aiops_user', 'password': 'aiops_pass', 'driver': 'com.mysql.cj.jdbc.Driver'}

def create_spark():
    return (SparkSession.builder.appName('batch-ingest-to-iceberg')
        .config('spark.sql.extensions', 'org.apache.iceberg.spark.extensions.IcebergSparkSessionExtensions')
        .config('spark.sql.catalog.local', 'org.apache.iceberg.spark.SparkCatalog')
        .config('spark.sql.catalog.local.type', 'hadoop')
        .config('spark.sql.catalog.local.warehouse', '/warehouse')
        .getOrCreate())

def ensure_namespace(spark):
    spark.sql('CREATE NAMESPACE IF NOT EXISTS local.bronze')
    spark.sql('CREATE NAMESPACE IF NOT EXISTS local.silver')
    spark.sql('CREATE NAMESPACE IF NOT EXISTS local.gold')

def read_mysql_table(spark, table_name):
    return spark.read.jdbc(url=MYSQL_URL, table=table_name, properties=MYSQL_PROPERTIES)

def write_iceberg(df, table_name, mode='overwrite'):
    df.write.format('iceberg').mode(mode).save(table_name)

def main():
    spark = create_spark()
    ensure_namespace(spark)
    customers = read_mysql_table(spark, 'raw_customers').withColumn('ingest_ts', current_timestamp())
    products = read_mysql_table(spark, 'raw_products').withColumn('ingest_ts', current_timestamp())
    orders = read_mysql_table(spark, 'raw_orders').withColumn('order_ts', to_timestamp(col('order_ts'))).withColumn('ingest_ts', current_timestamp())
    tickets = read_mysql_table(spark, 'raw_support_tickets').withColumn('created_ts', to_timestamp(col('created_ts'))).withColumn('ingest_ts', current_timestamp())
    write_iceberg(customers, 'local.bronze.customers')
    write_iceberg(products, 'local.bronze.products')
    write_iceberg(orders, 'local.bronze.orders')
    write_iceberg(tickets, 'local.bronze.support_tickets')
    silver_customers = customers.dropDuplicates(['customer_id']).filter(col('email').isNotNull())
    silver_products = products.dropDuplicates(['product_id']).filter(col('unit_price') > 0)
    silver_orders = orders.dropDuplicates(['order_id']).filter(col('quantity') > 0)
    silver_tickets = tickets.dropDuplicates(['ticket_id'])
    write_iceberg(silver_customers, 'local.silver.dim_customers')
    write_iceberg(silver_products, 'local.silver.dim_products')
    write_iceberg(silver_orders, 'local.silver.fact_orders')
    write_iceberg(silver_tickets, 'local.silver.fact_support_tickets')
    customer_360 = (silver_customers.alias('c')
        .join(silver_orders.alias('o'), col('c.customer_id') == col('o.customer_id'), 'left')
        .join(silver_tickets.alias('t'), col('c.customer_id') == col('t.customer_id'), 'left')
        .groupBy(col('c.customer_id'), col('c.first_name'), col('c.last_name'), col('c.segment'))
        .agg(_count(col('o.order_id')).alias('total_orders'), _sum(col('o.order_amount')).alias('total_revenue'), _count(col('t.ticket_id')).alias('total_tickets'), _avg(col('t.resolution_minutes')).alias('avg_resolution_minutes')))
    write_iceberg(customer_360, 'local.gold.customer_360')
    revenue_by_category = (silver_orders.alias('o').join(silver_products.alias('p'), col('o.product_id') == col('p.product_id'), 'inner').groupBy('p.category').agg(_count('o.order_id').alias('order_count'), _sum('o.order_amount').alias('revenue')))
    write_iceberg(revenue_by_category, 'local.gold.revenue_by_category')
    ticket_summary = silver_tickets.groupBy('issue_type', 'priority', 'status').agg(_count('ticket_id').alias('ticket_count'), _avg('resolution_minutes').alias('avg_resolution_minutes'))
    write_iceberg(ticket_summary, 'local.gold.ticket_summary')
    print('Batch Bronze/Silver/Gold Iceberg tables created successfully.')
    spark.stop()

if __name__ == '__main__':
    main()
