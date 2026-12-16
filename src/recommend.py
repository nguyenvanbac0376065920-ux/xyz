from datetime import datetime, timedelta


def get_history(conn, product_id, store_id, days=90):
    since = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d")
    return conn.execute("""
        SELECT recorded_at, price FROM Price_History
        WHERE product_id=? AND store_id=? AND recorded_at >= ?
        ORDER BY recorded_at
    """, (product_id, store_id, since)).fetchall()


def price_stats(history):
    prices = [p for _, p in history]
    return min(prices), max(prices), sum(prices) / len(prices)


def recommend(history, good_margin=1.05, wait_margin=1.15, alert_change=0.25):
    """規則式系統 (Rule-Based System)。回傳 (標籤, 理由)。"""
    low, high, avg = price_stats(history)
    current = history[-1][1]

    if len(history) >= 2:
        prev = history[-2][1]
        change = (current - prev) / prev
        if abs(change) >= alert_change:
            return "價格波動警示", f"與前一天相比變動 {change:+.0%}，請留意。"

    if current <= low:
        return "建議入手", f"目前價格 {current:.0f} 已是近 90 天最低價。"
    if current <= low * good_margin:
        return "值得考慮", f"目前價格接近近 90 天最低價 {low:.0f}。"
    if current > avg * wait_margin:
        return "建議觀望", f"目前價格明顯高於近 90 天平均價 {avg:.0f}。"
    return "價格正常", f"目前價格 {current:.0f} 處於一般水準。"
