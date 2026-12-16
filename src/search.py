from src.pricing import final_price


def get_coupon(conn, store_id):
    r = conn.execute("""SELECT discount_type, discount_value, min_order_value,
        max_discount, start_date, end_date FROM Coupons WHERE store_id=?""",
        (store_id,)).fetchone()
    if not r:
        return None
    keys = ["discount_type", "discount_value", "min_order_value",
            "max_discount", "start_date", "end_date"]
    return dict(zip(keys, r))


def compare(conn, keyword):
    rows = conn.execute("""
        SELECT p.canonical_name, s.store_id, s.store_name,
               s.base_shipping_fee, s.free_shipping_threshold, ph.price
        FROM Products p
        JOIN Price_History ph ON ph.product_id = p.product_id
        JOIN Stores s ON s.store_id = ph.store_id
        WHERE p.canonical_name LIKE ?
          AND ph.recorded_at = (SELECT MAX(recorded_at) FROM Price_History
                                WHERE product_id = p.product_id
                                  AND store_id = s.store_id)
    """, (f"%{keyword.lower()}%",)).fetchall()

    results = []
    for name, sid, sname, fee, thr, price in rows:
        store = {"base_shipping_fee": fee, "free_shipping_threshold": thr}
        coupon = get_coupon(conn, sid)
        results.append((name, sname, price, final_price(price, store, coupon)))
    return sorted(results, key=lambda r: r[3])
