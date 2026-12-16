import pandas as pd
import streamlit as st
from src.database import get_conn
from src.search import compare
from src.recommend import get_history, price_stats, recommend
from benchmark import run_benchmark
from src.cart import load_cart_data, brute_force, branch_and_bound
from src.agent import run_agent
from src.bootstrap import ensure_database

st.set_page_config(page_title="智慧消費品比價系統", page_icon="🛒")

st.title("智慧消費品比價與優惠推薦系統")
st.caption("Smart Price Comparison & Deal Finder")

ensure_database()  # 資料庫不存在或是空的時候，自動建立模擬資料

conn = get_conn()

# ---------- 一、商品比價 ----------
st.header("一、商品比價")
kw = st.text_input("請輸入商品名稱", "logitech")

if kw:
    data = compare(conn, kw)
    if data:
        st.dataframe(
            [{"商品名稱": n, "商家": s,
              "標價 (TWD)": p, "實際入手價 (TWD)": f}
             for n, s, p, f in data])
        best = data[0]
        st.success(f"最便宜：{best[1]}，實際入手價 {best[3]:.0f} TWD")
    else:
        st.warning("找不到符合的商品。")

# ---------- 二、歷史價格與購買建議 ----------
st.header("二、歷史價格與購買建議")

products = conn.execute("SELECT product_id, canonical_name FROM Products").fetchall()
stores = conn.execute("SELECT store_id, store_name FROM Stores").fetchall()

product = st.selectbox("選擇商品", products, format_func=lambda x: x[1])
store = st.selectbox("選擇商家", stores, format_func=lambda x: x[1])

history = get_history(conn, product[0], store[0])

if history:
    low, high, avg = price_stats(history)
    current = history[-1][1]

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("目前價格", f"{current:.0f}")
    c2.metric("90 天最低價", f"{low:.0f}")
    c3.metric("90 天最高價", f"{high:.0f}")
    c4.metric("90 天平均價", f"{avg:.0f}")

    label, reason = recommend(history)
    message = f"**{label}**：{reason}"
    if label in ("建議入手", "值得考慮"):
        st.success(message)
    elif label in ("建議觀望", "價格波動警示"):
        st.warning(message)
    else:
        st.info(message)

    df = pd.DataFrame(history, columns=["日期", "價格"]).set_index("日期")
    st.line_chart(df)
else:
    st.warning("沒有歷史價格資料。")

conn.close()

# ---------- 三、效能基準測試 ----------
st.header("三、演算法效能基準測試")
st.caption("比較線性搜尋 O(n) 與二元搜尋 O(log n) 在不同資料規模下的平均執行時間")

if st.button("執行 Benchmark"):
    with st.spinner("測試中..."):
        rows = run_benchmark()
    df = pd.DataFrame(rows)
    st.dataframe(df, hide_index=True)
    st.line_chart(df.set_index("資料筆數")[["線性搜尋 (ms)", "二元搜尋 (ms)"]])
    st.info("兩種方法的搜尋結果皆已驗證一致。")

# ---------- 四、多品項購物車最佳化 ----------
st.header("四、多品項購物車最佳化")
st.caption("比較窮舉法與分枝限界法，尋找總支出最低的跨店採購組合")

conn2 = get_conn()
all_products = conn2.execute(
    "SELECT product_id, canonical_name FROM Products").fetchall()
names = {pid: name for pid, name in all_products}
store_names = dict(conn2.execute(
    "SELECT store_id, store_name FROM Stores").fetchall())

chosen = st.multiselect("選擇購物車商品", list(names.keys()),
                        default=list(names.keys()),
                        format_func=lambda x: names[x])

if chosen and st.button("計算最佳採購組合"):
    cart_stores, prices = load_cart_data(conn2, chosen)
    cost_bf, best_bf, tried = brute_force(chosen, prices, cart_stores)
    cost_bb, best_bb, nodes = branch_and_bound(chosen, prices, cart_stores)

    st.success(f"最低總支出：{cost_bb:.0f} TWD")
    st.dataframe(
        [{"商品": names[p], "建議商家": store_names[s], "價格 (TWD)": prices[p][s]}
         for p, s in best_bb.items()],
        hide_index=True)

    c1, c2 = st.columns(2)
    c1.metric("窮舉法：嘗試組合數", tried)
    c2.metric("分枝限界法：搜尋節點數", nodes)

    if abs(cost_bf - cost_bb) < 1e-9:
        st.info("兩種方法的最佳結果一致。")
    else:
        st.error("兩種方法的結果不一致，請檢查演算法。")

conn2.close()

# ---------- 五、商品追蹤與價格通知 (軟體代理) ----------
st.header("五、商品追蹤與價格通知")
st.caption("軟體代理流程：感知（讀取最新價格）→ 推論（套用規則）→ 行動（產生建議）→ 回饋（寫入紀錄）")

if st.button("執行價格追蹤代理"):
    conn3 = get_conn()
    results = run_agent(conn3)
    conn3.close()

    alerts = [r for r in results if r["建議"] in ("建議入手", "值得考慮", "價格波動警示")]
    st.success(f"已檢查 {len(results)} 組商品與商家，其中 {len(alerts)} 組值得注意。")

    if alerts:
        st.subheader("值得注意的商品")
        st.dataframe(alerts, hide_index=True)

    st.subheader("全部檢查結果")
    st.dataframe(results, hide_index=True)
    st.info("結果已寫入 data/agent_log.csv。")
