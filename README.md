# 智慧消費品比價與優惠推薦系統
Smart Price Comparison & Deal Finder

本專案整合檔案結構、資料庫系統、演算法與效率分析，以及人工智慧，
協助消費者比較不同商家的商品價格、運費與優惠，並提供購買建議。

## 功能

1. **商品比價**：關鍵字搜尋，計算含運費與優惠券的「實際入手價」並由低到高排序。
2. **歷史價格與購買建議**：近 90 天最高、最低、平均價格與走勢圖，以規則式系統產生「建議入手／值得考慮／建議觀望／價格波動警示」。
3. **演算法效能基準測試**：比較線性搜尋 O(n) 與二元搜尋 O(log n) 在 1,000 至 100,000 筆資料下的執行時間。
4. **多品項購物車最佳化**：以窮舉法與分枝限界法（Branch and Bound）尋找總支出最低的跨店採購組合。
5. **商品追蹤與價格通知**：軟體代理依「感知、推論、行動、回饋」流程檢查價格並寫入紀錄。

## 對應課程內容

| 模組 | 內容 |
|---|---|
| File Structure（第 14 章） | 名稱標準化、雜湊表與碰撞處理（chaining）、反轉索引 |
| Database Systems（第 15 章） | SQLite、SQL、主鍵與外鍵、資料庫索引 |
| Algorithms & Efficiency（第 8–9 章） | 二元搜尋、排序、Big-O、Benchmark |
| Artificial Intelligence | 規則式知識表述、分枝限界搜尋、軟體代理 |

## 執行方式

```bash
pip install -r requirements.txt
python seed.py          # 建立模擬資料（data/price.db）
streamlit run app.py    # 啟動網頁介面
python -m pytest        # 執行測試（需先安裝 pytest）
```

## 專案結構

```
├── app.py              # Streamlit 網頁介面
├── benchmark.py        # 搜尋效能基準測試
├── seed.py             # 產生模擬資料
├── data/price.db       # SQLite 資料庫
├── src/
│   ├── database.py     # 資料表建立
│   ├── pricing.py      # 運費、優惠券與實際入手價計算
│   ├── search.py       # 商品搜尋與比價
│   ├── recommend.py    # 規則式購買建議
│   ├── cart.py         # 購物車最佳化（窮舉法、分枝限界法）
│   ├── agent.py        # 價格追蹤代理
│   ├── normalize.py    # 名稱標準化
│   ├── hashtable.py    # 雜湊表
│   └── inverted_index.py  # 反轉索引
└── tests/              # 自動化測試
```

## 資料說明

本專案使用自行建立的模擬商品與價格資料，僅供課程展示使用。
