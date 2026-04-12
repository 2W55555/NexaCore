import sqlite3
conn = sqlite3.connect('ai_script.db')
c = conn.cursor()
b = c.execute("SELECT id FROM brands WHERE name='广汽传祺'").fetchone()
if b:
    bid = b[0]
    mids = [r[0] for r in c.execute(f"SELECT id FROM car_models WHERE brand_id={bid}").fetchall()]
    if mids:
        ids = ",".join(str(x) for x in mids)
        c.execute(f"DELETE FROM car_selling_points WHERE model_id IN ({ids})")
        c.execute(f"DELETE FROM promotions WHERE model_id IN ({ids})")
        c.execute(f"DELETE FROM car_models WHERE brand_id={bid}")
    c.execute(f"DELETE FROM brands WHERE id={bid}")
    conn.commit()
    print("Cleaned OK")
else:
    print("No data to clean")
conn.close()
