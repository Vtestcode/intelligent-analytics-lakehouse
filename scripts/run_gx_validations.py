import pandas as pd
import mysql.connector
from great_expectations.dataset import PandasDataset
from common import MYSQL_CONFIG
EXPECTATIONS = {
    'raw_customers': {'not_null': ['customer_id', 'email', 'segment'], 'unique': ['customer_id', 'email']},
    'raw_products': {'not_null': ['product_id', 'product_name', 'unit_price'], 'unique': ['product_id']},
    'raw_orders': {'not_null': ['order_id', 'customer_id', 'product_id', 'order_ts'], 'unique': ['order_id']},
    'raw_support_tickets': {'not_null': ['ticket_id', 'customer_id', 'issue_type', 'status'], 'unique': ['ticket_id']},
}

def fetch_df(table_name):
    conn = mysql.connector.connect(**MYSQL_CONFIG)
    df = pd.read_sql(f'SELECT * FROM {table_name}', conn)
    conn.close()
    return df

def validate_table(table_name):
    df = fetch_df(table_name)
    gx_df = PandasDataset(df)
    for col in EXPECTATIONS[table_name]['not_null']:
        gx_df.expect_column_values_to_not_be_null(col)
    for col in EXPECTATIONS[table_name]['unique']:
        gx_df.expect_column_values_to_be_unique(col)
    result = gx_df.validate()
    print(f'{table_name} validation success = {result["success"]}')
    if not result['success']:
        raise ValueError(f'Validation failed for {table_name}')

def main():
    for table_name in EXPECTATIONS:
        validate_table(table_name)
    print('All Great Expectations validations passed.')

if __name__ == '__main__':
    main()
