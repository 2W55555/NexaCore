import sqlite3
conn = sqlite3.connect('ai_script.db')
c = conn.cursor()
c.execute("DELETE FROM promotions WHERE promo_type NOT IN ('PRICE_OFF','SUBSIDY','INSTALLMENT','GIFT','LIMITED')")
conn.commit(); conn.close()
print('Fixed')
