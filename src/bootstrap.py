import os
import random
import sqlite3
from datetime import datetime, timedelta

from src.database import get_conn, init_db

DB_PATH = "data/price.db"


def _is_ready(path):
    """資料庫存在且已有價格資料時回傳 True。"""
    if not os.path.exists(path):
        return False
    try:
        conn = sqlite3.connect(path)
        n = conn.execute("SELECT COUNT(*) FROM Price_History").fetchone()[0]
        conn.close()
        return n > 0
    except sqlite3.Error:
        return False


def _seed(conn):
    rng = random.Random(42)  # 固定亂數種子，每次建立的資料都相同

    for table in ("Price_History", "Product_Aliases", "Coupons", "Products", "Stores"):
        conn.execute(f"DELETE FROM {table}")

    conn.executemany(
        "INSERT INTO Stores(store_name, base_shipping_fee, free_shipping_threshold) "
        "VALUES (?,?,?)",
        [("商店 A", 80, 1000), ("商店 B", 60, 1500), ("商店 C", 100, 800)])

    conn.executemany(
        "INSERT INTO Products(canonical_name, category, brand, model) VALUES (?,?,?,?)",
        [("logitech mx master 3s", "mouse", "logitech", "mx master 3s"),
         ("keychron k2", "keyboard", "keychron", "k2"),
         ("anker 65w charger", "charger", "anker", "65w")])

    today = datetime.now()
    for pid, base in [(1, 3000), (2, 2500), (3, 1200)]:
        for sid in (1, 2, 3):
            for d in range(90):
                price = round(base * rng.uniform(0.85, 1.15) + sid * 20)
                day = (today - timedelta(days=d)).strftime("%Y-%m-%d")
                conn.execute(
                    "INSERT INTO Price_History(product_id, store_id, price, recorded_at) "
                    "VALUES (?,?,?,?)", (pid, sid, price, day))

    conn.execute("""INSERT INTO Coupons(store_id, discount_type, discount_value,
        min_order_value, max_discount, start_date, end_date)
        VALUES (1,'percent',10,1000,100,'2026-01-01','2030-12-31')""")
    conn.commit()


def ensure_database(path=DB_PATH):
    """若資料庫不存在或是空的，自動建立資料表並寫入模擬資料。"""
    if _is_ready(path):
        return
    try:
        conn = get_conn(path)
        init_db(conn)
    except sqlite3.DatabaseError:
        # 檔案損毀：刪除後重建
        os.remove(path)
        conn = get_conn(path)
        init_db(conn)
    _seed(conn)
    conn.close()
