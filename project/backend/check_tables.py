from app.database import engine, Base
from app.models import *  # 必须导入模型才能注册到Base.metadata
Base.metadata.create_all(bind=engine)
import sqlite3
c = sqlite3.connect("ai_script.db")
tables = c.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
print("Tables created:", [t[0] for t in tables])
schema = c.execute("SELECT sql FROM sqlite_master WHERE name='users'").fetchone()
print("\nusers table schema:")
if schema: print(schema[0])
else: print("NOT FOUND!")
