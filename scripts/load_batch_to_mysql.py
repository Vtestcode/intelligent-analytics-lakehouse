import csv
import os
from datetime import datetime
import mysql.connector
from common import MYSQL_CONFIG, BATCH_DIR

TABLE_FILE_MAP = {
    "customers": "customers.csv",
    "products": "products.csv",
    "orders": "orders.csv",
    "support_tickets": "support_tickets.csv",
}
INSERT_SQL = {
    "customers": "INSERT INTO raw_customers (customer_id, first_name, last_name, email, city, state, signup_date, segment) VALUES (%s,%s,%s,%s,%s,%s,%s,%s)",
    "products": "INSERT INTO raw_products (product_id, product_name, category, unit_price, active_flag) VALUES (%s,%s,%s,%s,%s)",
    "orders": "INSERT INTO raw_orders (order_id, customer_id, product_id, order_ts, quantity, order_amount, channel) VALUES (%s,%s,%s,%s,%s,%s,%s)",
    "support_tickets": "INSERT INTO raw_support_tickets (ticket_id, customer_id, created_ts, issue_type, priority, status, resolution_minutes) VALUES (%s,%s,%s,%s,%s,%s,%s)",
}
TRUNCATE_SQL = {
    "customers": "TRUNCATE TABLE raw_customers",
    "products": "TRUNCATE TABLE raw_products",
    "orders": "TRUNCATE TABLE raw_orders",
    "support_tickets": "TRUNCATE TABLE raw_support_tickets",
}

def load_table(cursor, table_name, file_name):
    file_path = os.path.join(BATCH_DIR, file_name)
    with open(file_path, 'r', newline='', encoding='utf-8') as f:
        reader = csv.reader(f)
        next(reader)
        cursor.execute(TRUNCATE_SQL[table_name])
        rows = [tuple(r) for r in reader]
        cursor.executemany(INSERT_SQL[table_name], rows)
        cursor.execute('INSERT INTO batch_audit (table_name, file_name, row_count, load_ts, status) VALUES (%s,%s,%s,%s,%s)', (table_name, file_name, len(rows), datetime.utcnow(), 'SUCCESS'))
        print(f'Loaded {len(rows)} rows into {table_name}')

def main():
    conn = mysql.connector.connect(**MYSQL_CONFIG)
    conn.autocommit = False
    try:
        cur = conn.cursor()
        for table_name, file_name in TABLE_FILE_MAP.items():
            load_table(cur, table_name, file_name)
        conn.commit()
        cur.close()
        print('Batch files loaded successfully into MySQL raw landing.')
    except Exception as exc:
        conn.rollback()
        raise
    finally:
        conn.close()

if __name__ == '__main__':
    main()
