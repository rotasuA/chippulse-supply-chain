import sqlite3
import pandas as pd

with open("02_global_supply_sql.sql", "r", encoding="utf-8") as f:
    sql_script = f.read()

conn = sqlite3.connect("chippulse.db")
for stmt in sql_script.split(";"):
    lines = [ln for ln in stmt.splitlines() if not ln.strip().startswith("--")]
    stmt_clean = "\n".join(lines).strip()
    if not stmt_clean:
        continue
    if stmt_clean.upper().startswith(("SELECT", "WITH")):
        df = pd.read_sql_query(stmt_clean, conn)
        print("\n--- QUERY RESULT ---")
        print(df.to_string(index=False))
    else:
        conn.execute(stmt_clean)
        conn.commit()
conn.close()