import sqlite3
import json

conn = sqlite3.connect('questions.db')
conn.row_factory = sqlite3.Row
c = conn.cursor()
c.execute("SELECT * FROM questions LIMIT 2")
rows = [dict(r) for r in c.fetchall()]
with open("db_dump.json", "w", encoding="utf-8") as f:
    json.dump(rows, f, indent=4, ensure_ascii=False)
conn.close()
