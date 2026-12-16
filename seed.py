import os
from src.bootstrap import ensure_database, DB_PATH
from src.database import get_conn

# 重新建立模擬資料（會先刪除舊的資料庫）
if os.path.exists(DB_PATH):
    os.remove(DB_PATH)
ensure_database()

conn = get_conn()
n = conn.execute("SELECT COUNT(*) FROM Price_History").fetchone()[0]
conn.close()
print(f"已建立模擬資料：{n} 筆價格紀錄。")
