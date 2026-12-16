from itertools import product as cartesian
from src.pricing import final_price
from src.search import get_coupon


def load_cart_data(conn, product_ids):
    """Lấy thông tin cửa hàng và giá mới nhất của từng sản phẩm ở từng cửa hàng."""
    stores = {}
    for sid, fee, thr in conn.execute(
            "SELECT store_id, base_shipping_fee, free_shipping_threshold FROM Stores"):
        stores[sid] = {"base_shipping_fee": fee,
                       "free_shipping_threshold": thr,
                       "coupon": get_coupon(conn, sid)}
    prices = {}
    for pid in product_ids:
        rows = conn.execute("""
            SELECT store_id, price FROM Price_History ph
            WHERE product_id = ?
              AND recorded_at = (SELECT MAX(recorded_at) FROM Price_History
                                 WHERE product_id = ph.product_id
                                   AND store_id = ph.store_id)
        """, (pid,)).fetchall()
        prices[pid] = dict(rows)
    return stores, prices


def total_cost(assignment, prices, stores):
    """assignment: {product_id: store_id}. Tổng tiền thực trả (đã tính ship và coupon)."""
    subtotals = {}
    for pid, sid in assignment.items():
        subtotals[sid] = subtotals.get(sid, 0) + prices[pid][sid]
    total = 0
    for sid, sub in subtotals.items():
        s = stores[sid]
        total += final_price(sub, s, s["coupon"])
    return total


def brute_force(pids, prices, stores):
    """Thử mọi tổ hợp. Trả về (chi phí tốt nhất, phương án, số tổ hợp đã thử)."""
    best_cost, best, tried = float("inf"), None, 0
    options = [list(prices[p].keys()) for p in pids]
    for combo in cartesian(*options):
        tried += 1
        assign = dict(zip(pids, combo))
        c = total_cost(assign, prices, stores)
        if c < best_cost:
            best_cost, best = c, assign
    return best_cost, best, tried


def _max_possible_discount(pids, prices, stores):
    """Mức giảm giá tối đa có thể có (dùng làm cận dưới an toàn)."""
    all_max = sum(max(prices[p].values()) for p in pids)
    total = 0
    for s in stores.values():
        c = s["coupon"]
        if c is None:
            continue
        if c["max_discount"] is not None:
            total += c["max_discount"]
        elif c["discount_type"] == "percent":
            total += all_max * c["discount_value"] / 100
        else:
            total += c["discount_value"]
    return total


def branch_and_bound(pids, prices, stores):
    """Branch and Bound. Trả về (chi phí tốt nhất, phương án, số nút đã duyệt)."""
    n = len(pids)
    # suffix[i] = tổng giá thấp nhất của các món từ vị trí i trở đi
    suffix = [0] * (n + 1)
    for i in range(n - 1, -1, -1):
        suffix[i] = suffix[i + 1] + min(prices[pids[i]].values())
    max_disc = _max_possible_discount(pids, prices, stores)

    state = {"best_cost": float("inf"), "best": None, "nodes": 0}

    def dfs(i, assign, chosen_sum):
        state["nodes"] += 1
        # Cận dưới: tiền hàng đã chọn + giá thấp nhất các món còn lại - giảm giá tối đa
        lower = chosen_sum + suffix[i] - max_disc
        if lower >= state["best_cost"]:
            return  # cắt nhánh (pruning)
        if i == n:
            c = total_cost(assign, prices, stores)
            if c < state["best_cost"]:
                state["best_cost"], state["best"] = c, dict(assign)
            return
        pid = pids[i]
        for sid, price in sorted(prices[pid].items(), key=lambda x: x[1]):
            assign[pid] = sid
            dfs(i + 1, assign, chosen_sum + price)
            del assign[pid]

    dfs(0, {}, 0)
    return state["best_cost"], state["best"], state["nodes"]
