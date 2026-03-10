import json
import os
import random
import time
from datetime import datetime, timedelta, timezone
from confluent_kafka import Producer
from common import KAFKA_BOOTSTRAP_SERVERS, KAFKA_TOPIC, SAMPLE_EVENTS_DIR

EVENT_TYPES = ["prompt", "response", "token_usage", "latency", "error"]
MODEL_NAMES = ["gpt-4.1", "gpt-4.1-mini", "claude-3.5-sonnet", "llama-3.1-70b"]
CHANNELS = ["web", "mobile", "internal_agent"]
ERROR_CODES = ["TIMEOUT", "RATE_LIMIT", "INVALID_PROMPT", "UPSTREAM_500"]

def delivery_report(err, msg):
    if err is not None:
        print(f"Delivery failed for event: {err}")
    else:
        print(f"Event delivered to {msg.topic()} [{msg.partition()}] offset={msg.offset()}")

def build_event(idx):
    event_type = random.choice(EVENT_TYPES)
    base = {
        "event_id": f"evt-{idx}-{random.randint(100000, 999999)}",
        "event_type": event_type,
        "customer_id": random.choice([1001,1002,1003,1004,1005]),
        "session_id": f"sess-{random.randint(10000, 99999)}",
        "model_name": random.choice(MODEL_NAMES),
        "channel": random.choice(CHANNELS),
        "event_ts": (datetime.now(timezone.utc) - timedelta(seconds=random.randint(0, 300))).isoformat(),
        "prompt_chars": random.randint(40, 800),
        "response_chars": random.randint(100, 2200),
        "tokens_in": random.randint(20, 600),
        "tokens_out": random.randint(50, 1500),
        "latency_ms": random.randint(100, 4000),
        "status": "ok",
        "error_code": None,
    }
    if event_type == 'error':
        base['status'] = 'error'
        base['error_code'] = random.choice(ERROR_CODES)
    return base

def load_seed_events():
    p = os.path.join(SAMPLE_EVENTS_DIR, 'events_seed.json')
    if os.path.exists(p):
        with open(p, 'r', encoding='utf-8') as f:
            return json.load(f)
    return []

def main():
    producer = Producer({'bootstrap.servers': KAFKA_BOOTSTRAP_SERVERS})
    seed_events = load_seed_events()
    total = 50
    for i in range(total):
        event = seed_events[i] if i < len(seed_events) else build_event(i)
        producer.produce(KAFKA_TOPIC, json.dumps(event).encode('utf-8'), callback=delivery_report)
        producer.poll(0)
        time.sleep(0.1)
    producer.flush()
    print(f'Produced {total} streaming events to topic {KAFKA_TOPIC}')

if __name__ == '__main__':
    main()
