import sqlite3
c = sqlite3.connect("ai_script.db")
for row in c.execute("SELECT name, sql FROM sqlite_master WHERE type='table'"):
    print(f"--- {row[0]} ---")
    print(row[1])
    print()
