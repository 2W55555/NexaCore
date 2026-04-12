"""广汽传祺知识库数据导入脚本 - 2026年4月促销政策"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.database import SessionLocal, engine
from app.models import Brand, CarModel, CarSellingPoint, Promotion
from datetime import datetime


def get_or_create_brand(db, name, name_en=None):
    brand = db.query(Brand).filter(Brand.name == name, Brand.status == 1).first()
    if brand:
        return brand.id
    brand = Brand(name=name, name_en=name_en or name, sort_order=1)
    db.add(brand)
    db.flush()
    return brand.id


def create_model(db, brand_id, series, model_name, pmin=None, pmax=None, category="SUV"):
    model = CarModel(
        brand_id=brand_id,
        series_name=series,
        model_name=model_name,
        price_min=pmin,
        price_max=pmax,
        category=category,
    )
    db.add(model)
    db.flush()
    return model.id


def add_selling_point(db, model_id, category, title, content):
    sp = CarSellingPoint(model_id=model_id, category=category, title=title, content=content)
    db.add(sp)


def add_promotion(db, model_id, promo_type, title, content, discount=None):
    promo = Promotion(
        model_id=model_id,
        promo_type=promo_type,
        title=title,
        content=content,
        discount_amount=discount,
        valid_from=datetime(2026, 4, 1),
        valid_to=datetime(2026, 4, 30),
    )
    db.add(promo)


def main():
    db = SessionLocal()
    try:
        bid = get_or_create_brand(db, "广汽传祺", "GAC Trumpchi")
        print(f"品牌ID: {bid}")

        # ====== 向往系列 ======
        xw_models = {
            "向往M8乾崑2026款": ("向往", "M8乾崑2026款", 219800, None),
            "向往M8鸿蒙座舱版": ("向往", "M8鸿蒙座舱版(不含2026款)", 229800, None),
            "向往M8宗师PHEV": ("向往", "M8宗师PHEV", 259800, None),
            "向往S7": ("向往", "S7", 195800, 229800),
            "向往S9": ("向往", "S9", 249900, None),
        }

        xw_promos = {
            "向往M8乾崑2026款": """【全融礼】0首付起，5年期，前2年0息
【轻松置换礼】置换补贴至高13000元（仅限2026款）
限时享20000元/华为乾崑ADS高阶功能包补贴
补贴按「享受灵动话聊、连续包月499元/月，月卡」20元/月，年卡4999元/年
【奢享贵宾礼】7×24小时厂家专属团队服务
【无忧质保礼】整车5年或15万公里质保；三电终身质保（限首任车主且非营运车辆）；5年免费道路救援；首年维保免费限上门取送车
【乐享智联礼】终身免费不限量基础流量，3年15G/月免费娱乐流量
【老友焕新礼】祺行无忧基金双倍膨胀权益""",
            "向往M8鸿蒙座舱版": """【全融礼】0首付起，5年期，前2年0息
【豪华升级礼】赠送价值2万元选装套：二排DeepSoft零重力座椅，16扬声音响，智能冷暖9.01车载冰箱
【奢享贵宾礼】7×24小时厂家专属团队服务
【无忧质保礼】整车5年或15万公里质保；三电终身质保（限首任车主且非营运车辆）；5年免费道路救援；首年维保免费限上门取送车
【乐享智联礼】终身免费远程车控，终免免费在线导航，终身免费智能语音在线、终身免费系统OTA升级
【老友焕新礼】祺行无忧基金双倍膨胀权益""",
            "向往M8宗师PHEV": """【全融礼】0首付起，5年期，前2年0息
【轻松置换礼】置换补贴至高13000元*
价值25000元智驾系统免费送
【无忧质保礼】三电终身质保（限首任车主且非营运车辆），首年维保免费限道路救援上门取送车，3年免费道路救援
【乐享智联礼】终身免费远程车控、终身免费智能语音在线导航、终身免费系统OTA升级、终身免费不限量基础流量、3年6G/月免费娱乐流量
【老友焕新礼】祺行无忧基金双倍膨胀权益""",
            "向往S7": """【全融礼】0首付起，5年期，前2年0息
【全场景安心智行】价值25000元域NDA免费送（仅限激光雷达版本）
【安心用车保障】三电终身质保（限首任车主且非营运车辆）
【全天候尊享服务】7×24小时厂家直服、道路救援终身保障，首年维保免费上门取送
【流量随心享】终身不限量基础流量，3年每月15G娱乐流量
【老友焕新礼】祺行无忧基金双倍膨胀权益""",
            "向往S9": """【全融礼】0首付起，12-60期超低息
【选装礼】限时免费选装价值6000元黑骑士外饰（黑夜骑士外饰含黑生后视镜饰条、冷萃电镀车标、黑色后牌照侧窗双尾翼钢琴黑饰条、酷黑轮毂）
【智行礼】高阶20000元华为乾崑ADS4价值功能包补贴
【质保礼】5年或15万公里整车质保；三电终身质保（限首任车主且非营运车辆）；5年免费道路救援（首年维保免费限上门取送车）
【智联礼】终身免费基础流量，3年免费娱乐流量(15G/月)
【老友焕新礼】祺行无忧基金双倍膨胀权益""",
        }

        for mname, (series, full_name, pmin, pmax) in xw_models.items():
            mid = create_model(db, bid, series, full_name, pmin, pmax, "MPV")
            print(f"  + 车型: {full_name} (id={mid})")
            if mname in xw_promos:
                add_promotion(db, mid, "INSTALLMENT", f"{mname}-4月促销", xw_promos[mname])
                add_selling_point(db, mid, "核心卖点", "金融方案", xw_promos[mname])

        # ====== 燃油+E系列 ======
        e_models = {
            "M8 HEV": ("M8", "M8 HEV", 219800, None, "MPV"),
            "M8大师/宗师": ("M8", "M8 大师/宗师", 229800, 266800, "MPV"),
            "M6": ("M6", "M6", 119800, 139800, "MPV"),
            "E8 PHEV": ("E8", "E8(PHEV)", 179800, None, "MPV"),
            "E8荣耀": ("E8", "E8(荣耀)", 216800, None, "MPV"),
            "GS8": ("GS8", "GS8", 172800, 205800, "SUV"),
            "GS4 MAX": ("GS4", "GS4 MAX", 115800, 125800, "SUV"),
            "GS3速递": ("GS3", "GS3速递", 79800, 99800, "SUV"),
            "影豹": ("影豹", "影豹", 118000, 158000, "SEDAN"),
        }

        e_promos = {
            "M8 HEV": """【轻松置换礼】置换补贴10000元起*
国家以旧换新补贴：补贴12000元+*
【无忧质保礼】三电终身质保（限首任车主且非营运车辆）
【老友焕新礼】祺行无忧基金双倍膨胀权益
备注：活动时间：4月1日-4月30日
*置换新礼具体以广汽集团品牌旧车置换12000元，其他10000元
*国家以旧换新补贴以政策为准""",
            "M8大师/宗师": """【全融礼】0首付起，5年期，前2年0息
【置换补贴礼】置换补贴至高18000元*
【无忧质保礼】混动车型三电终身质保（限首任车主且非营运车辆）
【乐享智联礼】终身免费基础流量，3年免费娱乐流量(6G/月)
【老友焕新礼】祺行无忧基金双倍膨胀权益
备注：*置换礼具体为传祺M8旧车置换18000元，其他旧车13000元""",
            "M6": """【金融礼】6万贷0息
【置换补贴礼】置换补贴6000元
【限时补贴礼】至高补贴23000元
【老友焕新礼】祺行无忧基金双倍膨胀权益""",
            "E8 PHEV": """【全融礼】0首付起，5年期，前2年0息
【品牌礼通·升级礼】E8龙腾+：下拉即享原厂升级"冰镇彩电"
套装（二排冰箱+吸顶电视+隐藏款记录仪）
【终身无忧礼】三电终身质保（限首任车主且非营运车辆）、三电8年15万公里质保（非首任车主非营运）、3年10万公里整车质保（非营运）
【满电畅玩·配套礼】导航天线、智能语音在线、免费远程车控、在线升级、不限音量基础流量、3年免费娱乐流量(6G/月)
【老友焕新礼】祺行无忧基金双倍膨胀权益""",
            "E8荣耀": """【全融礼】0首付起，5年期，前2年0息
【幸福专享·置换礼】置换补贴8000元
【无忧售后礼】（限首任车主且非营运）三电终身质保、三电8年15万公里质保（万非首任车主非营运）、3年10万公里整车质保（非营运车）
【活力畅玩礼】终身免费远程车控、在线导航、智能语音在线、终身免费系统OTA升级、不限量基础流量、3年免费娱乐流量(6G/月)
【老友焕新礼】祺行无忧基金双倍膨胀权益""",
            "GS8": """【全融礼】0首付起，5年期，前2年0息
【置换补贴礼】13000元
【限时补贴礼】15000元
【质保礼】5年或15万公里整车质保
【流量礼】终身免费基础流量，3年免费娱乐流量(6G/月)
【服务礼】免费道路救援服务
【老友焕新礼】祺行无忧基金双倍膨胀权益""",
            "GS4 MAX": """马上新价9.28万元起（不含国家补贴）
更可叠加国补补贴！
终身免费基础流量、娱乐流量3年免费娱乐流量(6G/月)，无车联网功能车型除外
【金融礼】6万贷0息
【老友焕新礼】祺行无忧基金双倍膨胀权益""",
            "GS3速递": """马上新价6.38万元起（不含国家补贴）
更可叠加国补补贴！
智慧流量礼：终身免费基础流量、3年免费娱乐流量(6G/月)，无车联网功能车型除外
【金金融礼】6万贷0息
【老友焕新礼】祺行无忧基金双倍膨胀权益""",
            "影豹": """马上新价9.87万元起（不含国家补贴）
更可叠加国补补贴！
终身免费基础流量、娱乐流量3年免费娱乐流量(6G/月)
【金金融礼】6万贷0息
【老友焕新礼】祺行无忧基金双倍膨胀权益""",
        }

        for mname, (series, full_name, pmin, pmax, cat) in e_models.items():
            mid = create_model(db, bid, series, full_name, pmin, pmax, cat)
            print(f"  + 车型: {full_name} (id={mid})")
            if mname in e_promos:
                add_promotion(db, mid, "INSTALLMENT", f"{mname}-4月促销", e_promos[mname])
                add_selling_point(db, mid, "核心卖点", "金融方案", e_promos[mname])

        # ====== 价格表中的其他车型 ======
        price_models = [
            # 速系列
            ("速", "26款 速 劲智版", 99800, None, "SEDAN"),
            ("速", "26款 速 劲享版", 89800, None, "SEDAN"),
            ("速", "26款 速 劲取版", 79800, None, "SEDAN"),
            # G*4
            ("G*4", "G*4 MAX 领航版", 115800, None, "SUV"),
            ("G*4", "G*4 MAX 旗舰版", 125800, None, "SUV"),
            # 豹
            ("豹", "*豹1.5T R-style版", 128000, None, "SEDAN"),
            ("豹", "*豹1.5T R-style劲享版", 118000, 98000, "SEDAN"),
            ("豹", "*豹2.0T R MAX", 158000, None, "SEDAN"),
            ("豹", "*豹2.0T R PRO", 138000, None, "SEDAN"),
            # M*6
            ("M*6", "M*6 PRO尊享", 139800, None, "MPV"),
            ("M*6", "M*6 PRO豪华", 129800, None, "MPV"),
            ("M*6", "M*6 PRO精英", 119800, None, "MPV"),
            ("M*6", "M*6 MAX 豪华", 132800, None, "MPV"),
            # G*8
            ("G*8", "24款G*8燃油四驱", 205800, None, "SUV"),
            ("G*8", "24款G*8燃油两驱", 186800, None, "SUV"),
            ("G*8", "25款G*8燃油四驱(五座版)", 172800, None, "SUV"),
            ("G*8", "25款G*8燃油两驱(五座版)", 159800, None, "SUV"),
            # M*8
            ("M*8", "M*8大师尊贵", 229800, None, "MPV"),
            ("M*8", "M*8大师超级混动", 266800, None, "MPV"),
            ("M*8", "26款 M*8 HEV 尊贵版", 219800, None, "MPV"),
            ("M*8", "26款 M*8 HEV 至尊版", 239800, None, "MPV"),
            # E*9
            ("E*9", "E*9超级快充宗师", 392800, None, "MPV"),
            ("E*9", "E*9超级快充冠军", 352800, None, "MPV"),
            ("E*9", "E*9超级快充享", 322800, None, "MPV"),
            # E*8
            ("E*8", "E*8 **光辉+", 238800, None, "MPV"),
            ("E*8", "E*8 **星夜+", 238800, None, "MPV"),
            ("E*8", "E*8 MAX*", 232800, None, "MPV"),
            ("E*8", "E*8 PRO*", 216800, None, "MPV"),
            ("E*8", "E*8 荣耀版", 179800, None, "MPV"),
            ("E*8", "E*8 智*（带双侧电动滑移门）", 169800, None, "MPV"),
            ("E*8", "E*8 智*", 166800, None, "MPV"),
            # 向往S*7
            ("向往S*7", "向往S*7 四驱激光雷达版", 229800, None, "SUV"),
            ("向往S*7", "向往S*7 四驱版", 209800, None, "SUV"),
            ("向往S*7", "向往S*7 M*X激光雷达版", 215800, None, "SUV"),
            ("向往S*7", "向往S*7 M*X智驾版", 208800, None, "SUV"),
            ("向往S*7", "向往S*7 M*X版", 195800, None, "SUV"),
            ("向往S*7", "向往S*7 P*O+激光雷达版", 179800, None, "SUV"),
            ("向往S*7", "向往S*7 P*O+", 159800, None, "SUV"),
            # 向往S*9
            ("向往S*9", "向往S*9 乾崑 MAX（五座）", 229900, None, "SUV"),
            ("向往S*9", "向往S*9 乾崑 Ultra（五座）", 249900, None, "SUV"),
            ("向往S*9", "向往S*9 乾崑 MAX（选装六座）", 239900, None, "SUV"),
            ("向往S*9", "向往S*9 乾崑 Ultra（选装六座）", 259900, None, "SUV"),
            # 26款向往M*8
            ("26款向往M*8", "向往M*8乾崑 Ultra 头等舱", 389900, None, "MPV"),
            ("26款向往M*8", "向往M*8乾崑 Max 奢享舱", 349900, None, "MPV"),
            ("26款向往M*8", "向往M*8乾崑 鸿蒙座舱版", 309900, None, "MPV"),
            # 向往M*8
            ("向往M*8", "向往M*8乾崑 Ultra 头等舱", 409900, None, "MPV"),
            ("向往M*8", "向往M*8乾崑 Max 奢享舱", 379900, None, "MPV"),
            ("向往M*8", "向往M*8乾崑 Pro 舒享舱", 359900, None, "MPV"),
            ("向往M*8", "向往M*8 鸿蒙座舱版", 329900, None, "MPV"),
            ("向往M*8", "向往M*8 宗师 激光雷达版", 289900, None, "MPV"),
            ("向往M*8", "向往M*8 宗师 尊享版", 269900, None, "MPV"),
        ]

        for series, full_name, pmin, pmax, cat in price_models:
            mid = create_model(db, bid, series, full_name, pmin, pmax, cat)

        # 添加通用卖点
        common_points = [
            ("品牌优势", "广汽传祺品牌实力", "广汽传祺是中国自主品牌领军者之一，连续多年位列J.D. Power中国新车质量研究（IQS）中国品牌前列。拥有完整的研发制造体系，产品覆盖轿车、SUV、MPV全品类。"),
            ("技术优势", "混动技术领先", "广汽传祺GMC混动技术，采用2.0TM+THS功率分流混动系统，实现超低油耗与强劲动力的完美平衡。PHEV车型纯电续航超过100km，满足日常通勤需求。"),
            ("技术优势", "智能驾驶辅助", "配备华为乾崑ADS高阶智能驾驶系统，支持城市NDA领航辅助、高速NDA、自动泊车等功能。部分车型搭载华为鸿蒙座舱，智能化体验行业领先。"),
            ("服务优势", "超长质保政策", "全系提供三电终身质保（限首任车主非营运），整车5年或15万公里质保。赠送终身免费基础流量、3年免费娱乐流量（每月15G）。"),
            ("金融方案", "灵活金融方案", "支持0首付购车，最长60期分期，前2年0息政策。置换补贴最高可达20000元，另有国家以旧换新额外补贴12000元。"),
        ]

        for cat, title, content in common_points:
            add_selling_point(db, 1, cat, title, content)  # 用第一个车型的ID作为示例

        db.commit()
        print("\n✅ 广汽传祺知识库数据导入完成！")
        print(f"   品牌: 广汽传祺 (id={bid})")
        print(f"   车型数: {len(xw_models) + len(e_models) + len(price_models)} 款")
        print(f"   促销政策: {len(xw_promos) + len(e_promots)} 条")

    except Exception as e:
        db.rollback()
        print(f"❌ 导入失败: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    main()
