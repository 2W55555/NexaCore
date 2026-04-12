import sqlite3
import os
import bcrypt

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ai_script.db")


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def init_db():
    from app.database import engine, Base
    Base.metadata.create_all(bind=engine)

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    existing = cur.execute("SELECT COUNT(*) FROM users WHERE username='admin'").fetchone()[0]
    if existing > 0:
        print("Data already initialized, skipping.")
        conn.close()
        return

    pwd_hash = hash_password("admin123")

    print("Creating admin user...")
    cur.execute("INSERT INTO users (username, password_hash, role, status) VALUES (?, ?, ?, ?)",
               ("admin", pwd_hash, "admin", 1))

    print("Creating brands...")
    brands = [
        ("广汽传祺", "GAC Trumpchi", 1),
        ("比亚迪", "BYD", 2),
        ("吉利汽车", "Geely", 3),
        ("长城汽车", "Great Wall", 4),
        ("长安汽车", "Changan", 5),
        ("奇瑞汽车", "Chery", 6),
        ("一汽大众", "FAW-Volkswagen", 7),
        ("上汽大众", "SAIC Volkswagen", 8),
        ("东风日产", "Dongfeng Nissan", 9),
        ("广汽本田", "GAC Honda", 10),
        ("丰田", "Toyota", 11),
        ("本田", "Honda", 12),
        ("奔驰", "Mercedes-Benz", 13),
        ("宝马", "BMW", 14),
        ("奥迪", "Audi", 15),
        ("特斯拉", "Tesla", 16),
        ("蔚来", "NIO", 17),
        ("小鹏", "XPeng", 18),
        ("理想", "Li Auto", 19),
        ("问界", "AITO", 20),
    ]
    for b in brands:
        cur.execute("INSERT INTO brands (name, name_en, sort_order, status) VALUES (?, ?, ?, 1)", b)

    print("Creating car models...")
    models = [
        (1, "M8", "2024款传祺M8大师版 390T 至尊版", 17.99, 26.99, "MPV"),
        (1, "GS8", "2024款传祺GS8 领航系列 2.0TGDI", 18.68, 24.68, "SUV"),
        (1, "影豹", "2024款影豹 270T DCT J16版", 11.80, 14.80, "SEDAN"),
        (2, "秦PLUS", "2024款秦PLUS DM-i 荣耀版", 7.98, 14.58, "PHEV"),
        (2, "汉", "2024款汉 EV 荣耀版", 17.98, 29.98, "EV"),
    ]
    for m in models:
        cur.execute("INSERT INTO car_models (brand_id, series_name, model_name, price_min, price_max, category, status) VALUES (?, ?, ?, ?, ?, ?, 1)", m)

    print("Creating selling points for M8...")
    sp_data = [
        (1, "动力", "2.0T+8AT黄金动力组合", "搭载2.0T高功率涡轮增压发动机，最大功率185kW，最大扭矩400N·m，匹配爱信8AT变速箱，百公里加速8.4秒。", 1),
        (1, "空间", "超大乘坐空间MPV标杆", "车长5215mm，轴距3070mm，第二排独立航空座椅带加热通风按摩。", 2),
        (1, "智能", "ADiGO智能座舱系统", "14.6英寸中控大屏+高通8155芯片，支持语音交互、手机APP远程控制。", 3),
        (1, "安全", "全方位安全防护", "博世ESP 9.3、360°全景影像、ACC自适应巡航、AEB自动紧急制动。", 4),
        (1, "舒适", "NVH静音表现优异", "双层隔音玻璃+大量隔音材料，怠速噪音仅37dB。", 5),
    ]
    for sp in sp_data:
        cur.execute("INSERT INTO car_selling_points (model_id, category, title, content, sort_order, status) VALUES (?, ?, ?, ?, ?, 1)", sp)

    print("Creating promotions for M8...")
    promo_data = [
        (1, "PRICE_OFF", "限时现金优惠", "购车即享30000元现金优惠", 30000.00),
        (1, "SUBSIDY", "置换补贴至高20000元", "旧车置换最高享受20000元补贴（不限品牌）", 20000.00),
        (1, "INSTALLMENT", "0息分期方案", "首付低至20%，最长60期0利息，月供2800元起", None),
        (1, "GIFT", "进店试驾礼", "到店试驾送精美礼品，订车再送价值5000元精品礼包", None),
    ]
    for p in promo_data:
        cur.execute("INSERT INTO promotions (model_id, promo_type, title, content, discount_amount, is_active, created_at) VALUES (?, ?, ?, ?, ?, 1, datetime('now'))", p)

    print("Creating default prompt template...")
    template_content = """# Role\n\n你是一位拥有百万粉丝的汽车短视频编导。\n\n# Task\n\n根据用户提供的【主题词】，撰写包含【拍摄画面】+【口播台词】的短视频脚本。\n\n# Constraints\n\n1. 时长控制：总字数控制在 {{word_count_min}}-{{word_count_max}} 字左右。\n2. 黄金 {{hook_seconds}} 秒：开头第一句话必须是强力"钩子"。\n3. 拒绝书面语：台词必须口语化。\n4. 场景以4S店内为主。\n"""
    variables = '[{"name":"brand","label":"品牌名称","type":"text","default":"","required":true},{"name":"duration_min","label":"最短时长(秒)","type":"number","default":"15","required":false}]'
    cur.execute("""INSERT INTO prompt_templates
        (user_id, name, description, template_content, variables, is_system, is_default, use_count, status, created_at)
        VALUES (1, '通用口播脚本模板', '适用于所有品牌的通用模板', ?, ?, 1, 1, 0, 1, datetime('now'))""",
        (template_content, variables))

    conn.commit()
    conn.close()

    print("\n========================================")
    print("  初始化完成！")
    print("  账号: admin   密码: admin123")
    print("========================================")


if __name__ == "__main__":
    init_db()
