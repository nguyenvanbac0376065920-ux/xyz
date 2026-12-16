import os
import sqlite3


def get_conn(path="data/price.db"):
    folder = os.path.dirname(path)
    if folder:
        os.makedirs(folder, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db(conn):
    conn.executescript("""
    CREATE TABLE IF NOT EXISTS Products (
        product_id INTEGER PRIMARY KEY,
        canonical_name TEXT NOT NULL,
        category TEXT, brand TEXT, model TEXT
    );
    CREATE TABLE IF NOT EXISTS Stores (
        store_id INTEGER PRIMARY KEY,
        store_name TEXT NOT NULL,
        base_shipping_fee REAL DEFAULT 0,
        free_shipping_threshold REAL
    );
    CREATE TABLE IF NOT EXISTS Product_Aliases (
        alias_id INTEGER PRIMARY KEY,
        product_id INTEGER REFERENCES Products(product_id),
        store_id INTEGER REFERENCES Stores(store_id),
        alias_name TEXT
    );
    CREATE TABLE IF NOT EXISTS Price_History (
        record_id INTEGER PRIMARY KEY,
        product_id INTEGER REFERENCES Products(product_id),
        store_id INTEGER REFERENCES Stores(store_id),
        price REAL CHECK (price >= 0),
        currency TEXT DEFAULT 'TWD',
        recorded_at TEXT
    );
    CREATE TABLE IF NOT EXISTS Coupons (
        coupon_id INTEGER PRIMARY KEY,
        store_id INTEGER REFERENCES Stores(store_id),
        discount_type TEXT,
        discount_value REAL,
        min_order_value REAL DEFAULT 0,
        max_discount REAL,
        start_date TEXT, end_date TEXT,
        stackable INTEGER DEFAULT 0
    );
    CREATE INDEX IF NOT EXISTS idx_price_product_date
        ON Price_History(product_id, recorded_at);
    """)
    conn.commit()
