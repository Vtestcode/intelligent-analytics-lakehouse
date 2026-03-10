CREATE TABLE IF NOT EXISTS raw_customers (
    customer_id INT PRIMARY KEY,
    first_name VARCHAR(100),
    last_name VARCHAR(100),
    email VARCHAR(255),
    city VARCHAR(100),
    state VARCHAR(50),
    signup_date DATE,
    segment VARCHAR(50)
);
CREATE TABLE IF NOT EXISTS raw_products (
    product_id INT PRIMARY KEY,
    product_name VARCHAR(255),
    category VARCHAR(100),
    unit_price DECIMAL(10,2),
    active_flag VARCHAR(5)
);
CREATE TABLE IF NOT EXISTS raw_orders (
    order_id INT PRIMARY KEY,
    customer_id INT,
    product_id INT,
    order_ts DATETIME,
    quantity INT,
    order_amount DECIMAL(10,2),
    channel VARCHAR(50)
);
CREATE TABLE IF NOT EXISTS raw_support_tickets (
    ticket_id INT PRIMARY KEY,
    customer_id INT,
    created_ts DATETIME,
    issue_type VARCHAR(100),
    priority VARCHAR(20),
    status VARCHAR(50),
    resolution_minutes INT
);
CREATE TABLE IF NOT EXISTS batch_audit (
    audit_id INT AUTO_INCREMENT PRIMARY KEY,
    table_name VARCHAR(100),
    file_name VARCHAR(255),
    row_count INT,
    load_ts DATETIME,
    status VARCHAR(50)
);
