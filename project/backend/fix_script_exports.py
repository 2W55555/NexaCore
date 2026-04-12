import sqlite3

conn = sqlite3.connect('ai_script.db')
c = conn.cursor()

print('=== Cleaning script_exports dirty data ===')

# 查看脏数据
dirty = c.execute("SELECT id, script_id FROM script_exports WHERE script_id IS NULL").fetchall()
print(f'NULL script_id records: {len(dirty)}')
for r in dirty:
    print(f'  export_id={r[0]}, script_id={r[1]}')

# 删除所有script_id为NULL的导出记录
if dirty:
    c.execute("DELETE FROM script_exports WHERE script_id IS NULL")
    print(f'Deleted {c.rowcount} dirty records')

# 检查是否还有引用已不存在脚本的导出记录
orphaned = c.execute("""
    SELECT se.id, se.script_id FROM script_exports se
    LEFT JOIN scripts s ON se.script_id = s.id
    WHERE s.id IS NULL AND se.script_id IS NOT NULL
""").fetchall()
print(f'\nOrphaned exports (script deleted): {len(orphaned)}')
for r in orphaned:
    print(f'  export_id={r[0]}, script_id={r[1]}')

if orphaned:
    orphan_ids = ','.join(str(r[0]) for r in orphaned)
    c.execute(f"DELETE FROM script_exports WHERE id IN ({orphan_ids})")
    print(f'Deleted {c.rowcount} orphaned records')

conn.commit()

remaining = c.execute("SELECT COUNT(*) FROM script_exports").fetchone()[0]
print(f'\nRemaining exports: {remaining}')
print('Done!')
conn.close()
