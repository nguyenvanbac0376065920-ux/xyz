import csv
import os
from datetime import datetime
from src.recommend import get_history, recommend

LOG_PATH = "data/agent_log.csv"


def run_agent(conn):
    """Agent: 感知 -> 推論 -> 行動 -> 回饋. Trả về kết quả cho mọi sản phẩm x cửa hàng."""
    results = []
    products = conn.execute("SELECT product_id, canonical_name FROM Products").fetchall()
    stores = conn.execute("SELECT store_id, store_name FROM Stores").fetchall()

    for pid, pname in products:
        for sid, sname in stores:
            history = get_history(conn, pid, sid)          # 感知: lấy giá mới nhất
            if not history:
                continue
            label, reason = recommend(history)             # 推論: áp dụng luật
            results.append({                               # 行動: tạo khuyến nghị
                "商品": pname,
                "商家": sname,
                "目前價格": history[-1][1],
                "建議": label,
                "原因": reason,
            })

    _write_log(results)                                    # 回饋: ghi nhật ký
    return results


def _write_log(results):
    os.makedirs("data", exist_ok=True)
    new_file = not os.path.exists(LOG_PATH)
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(LOG_PATH, "a", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        if new_file:
            w.writerow(["檢查時間", "商品", "商家", "目前價格", "建議"])
        for r in results:
            w.writerow([now, r["商品"], r["商家"], r["目前價格"], r["建議"]])
