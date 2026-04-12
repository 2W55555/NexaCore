import sqlite3

conn = sqlite3.connect('ai_script.db')
c = conn.cursor()

print('=== 广汽传祺知识库数据验证 ===')
print()

brand = c.execute("SELECT id, name FROM brands WHERE name='广汽传祺'").fetchone()
if brand:
    print(f'[品牌] ID: {brand[0]}, 名称: {brand[1]}')
    bid = brand[0]
    
    # 查看car_models表结构
    print('\n--- car_models表结构 ---')
    columns = c.execute("PRAGMA table_info(car_models)").fetchall()
    for col in columns:
        print(f'  {col[1]} ({col[2]})')
    
    models = c.execute(f'SELECT COUNT(*) FROM car_models WHERE brand_id={bid}').fetchone()
    print(f'\n[统计] 车型总数: {models[0]}')
    
    # 使用正确的列名查询
    sample_models = c.execute(f'SELECT * FROM car_models WHERE brand_id={bid} LIMIT 10').fetchall()
    print('\n--- 部分车型样例 ---')
    if sample_models:
        col_names = [desc[0] for desc in c.description]
        print(f'列名: {col_names}')
        for m in sample_models[:5]:
            print(f'  {m}')
    
    sp_count = c.execute(f'SELECT COUNT(*) FROM car_selling_points WHERE model_id IN (SELECT id FROM car_models WHERE brand_id={bid})').fetchone()
    print(f'\n[统计] 卖点总数: {sp_count[0]}')
    
    promo_count = c.execute(f'SELECT COUNT(*) FROM promotions WHERE model_id IN (SELECT id FROM car_models WHERE brand_id={bid})').fetchone()
    print(f'[统计] 促销活动总数: {promo_count[0]}')

print('\n=== 验证完成 ===')
conn.close()
