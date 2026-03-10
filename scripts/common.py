import os
MYSQL_CONFIG = {
    "host": os.getenv("MYSQL_HOST", "mysql"),
    "port": int(os.getenv("MYSQL_PORT", "3306")),
    "database": os.getenv("MYSQL_DATABASE", "ai_ops"),
    "user": os.getenv("MYSQL_USER", "aiops_user"),
    "password": os.getenv("MYSQL_PASSWORD", "aiops_pass"),
}
POSTGRES_CONFIG = {
    "host": os.getenv("POSTGRES_HOST", "postgres"),
    "port": int(os.getenv("POSTGRES_PORT", "5432")),
    "database": os.getenv("POSTGRES_DB", "serving"),
    "user": os.getenv("POSTGRES_USER", "serving_user"),
    "password": os.getenv("POSTGRES_PASSWORD", "serving_pass"),
}
KAFKA_BOOTSTRAP_SERVERS = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "kafka:9092")
KAFKA_TOPIC = os.getenv("KAFKA_TOPIC", "aiops_events")
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
BATCH_DIR = os.path.join(DATA_DIR, "batch")
SAMPLE_EVENTS_DIR = os.path.join(DATA_DIR, "sample_events")
