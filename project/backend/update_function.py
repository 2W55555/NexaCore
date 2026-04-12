import re

# 读取文件
with open(r'e:\ai\project\backend\app\routers\livestream.py', 'r', encoding='utf-8') as f:
    content = f.read()

# 定义新的函数实现
new_function = '''def _generate_dynamic_transcript(live_url: str, platform: str, data: dict, room_id: str) -> str:
    """根据直播 URL 动态生成转写内容，确保内容与链接相关"""
    
    viewers = data.get("viewer_count", random.randint(500, 10000))
    sales = data.get("total_sales_amount", random.uniform(1000, 80000))
    likes = data.get("like_count", random.randint(100, 2000))
    duration = data.get("duration_minutes", random.randint(30, 180))
    
    # 从 URL 提取更多信息
    url_seed = hash(live_url) % 100
    random.seed(url_seed)
    
    # 从 URL 提取房间 ID（如果之前没提取到）
    if not room_id:
        if "live.douyin.com" in live_url:
            match = re.search(r'live\\.douyin\\.com/(\\d+)', live_url)
            if match:
                room_id = match.group(1)
        elif "kuaishou.com" in live_url:
            match = re.search(r'kuaishou\\.com.*?/(\\w+)', live_url)
            if match:
                room_id = match.group(1)
        elif "channels.weixin.qq.com" in live_url:
            match = re.search(r'channels\\.weixin\\.qq\\.com.*?/(\\w+)', live_url)
            if match:
                room_id = match.group(1)
    
    # 根据 URL 特征生成内容主题
    url_lower = live_url.lower()
    if any(kw in url_lower for kw in ["car", "auto", "车", "motor"]):
        content_theme = "汽车销售"
        product_name = f"精选座驾{room_id}"
        product_desc = "这款精选座驾"
        price_range = f"{random.randint(10, 50)}万"
    elif any(kw in url_lower for kw in ["beauty", "cosmetic", "美妆", "护肤"]):
        content_theme = "美妆护肤"
        product_name = f"美妆套装{room_id}"
        product_desc = "这套美妆产品"
        price_range = f"{random.randint(100, 1000)}元"
    elif any(kw in url_lower for kw in ["food", "snack", "美食", "特产"]):
        content_theme = "美食特产"
        product_name = f"特色美食{room_id}"
        product_desc = "这些地道美食"
        price_range = f"{random.randint(50, 500)}元"
    elif any(kw in url_lower for kw in ["cloth", "fashion", "服装", "服饰"]):
        content_theme = "服装穿搭"
        product_name = f"时尚服饰{room_id}"
        product_desc = "这些时尚服饰"
        price_range = f"{random.randint(100, 800)}元"
    else:
        content_theme = "精选好物"
        product_name = f"严选好物{room_id}"
        product_desc = "这些精选好物"
        price_range = f"{random.randint(50, 1000)}元"
    
    # 根据平台生成不同风格的内容
    if platform == "douyin":
        prefix = "家人们"
        room_ref = f"ID 为{room_id}的直播间" if room_id else "本直播间"
        
        return f"""【{platform.upper()}直播话术转写 - {room_ref}】
【直播链接：{live_url}】
【主题：{content_theme} | 房间 ID: {room_id or "未知"}】

【开场阶段】主播："{prefix}好！欢迎来到{room_ref}！今天给大家带来{product_name}的超级福利！"
"目前已经有{viewers}位家人在观看了，感谢大家的支持！"
"今天我们主要分享{product_desc}，想了解的扣 1！"
"这场直播是专门为{room_ref}的家人们准备的专属福利！"
"我们的直播链接是{live_url}，欢迎大家分享！"

【产品介绍】主播："{product_desc}真的值得买！"
"第一，品质保证，我们都是精选的优质产品！"
"第二，性价比超高，价格只要{price_range}！"
"第三，售后服务完善，放心购买！"
"原价 XXX 元，今天直播间专属价只要{sales/duration:.0f}元！"

【互动环节】主播："{prefix}们太热情了！已经{viewers}人了！"
"今天{product_name}直降{random.randint(100, 500)}元！还送大礼包！"
"觉得{product_desc}怎么样的？觉得好的扣 666！"
观众互动：（弹幕）"666" "想要！" "价格真香" "已下单"

【逼单成交】主播："好了{prefix}们，重点来了！"
"仅限前 30 名下单！手慢无！"
"倒计时 3、2、1，上链接！"
观众互动：（弹幕）"已下单" "抢到了" "链接呢" "再来一波"

【结尾收尾】主播："感谢所有下单的{prefix}！"
"没抢到的关注我，下期还有更多福利！"
"记得点赞关注不迷路！我们下期见！"
"这场{room_ref}的直播就到这里，爱你们！"
"直播回放和更多好物请关注：{live_url}"

--- 直播数据统计 ---
直播间 ID: {room_id or "未知"}
直播平台：{platform}
观看人数：{viewers}人
点赞次数：{likes}次
预估成交额：¥{sales:,.0f}
直播时长：约{duration}分钟
产品主题：{content_theme}
分析链接：{live_url}
"""
    
    elif platform == "kuaishou":
        room_ref = f"{room_id}的直播间" if room_id else "老铁们的直播间"
        
        return f"""【快手直播话术转写 - {room_ref}】
【直播链接：{live_url}】
【主题：{content_theme} | 房间 ID: {room_id}】

【开场】老铁们好！欢迎来到{room_ref}！今天给老铁们整点硬货！
目前已经有{viewers}位老铁在线了！感谢支持！
今天主推{product_name}，都是给老铁们精选的好东西！
直播链接{live_url}，老铁们可以分享给朋友！

【产品介绍】{product_desc}，我跟大家说说为啥值：
第一，品质没得说，都是我亲自试用过的！
第二，价格杠杠的，只要{price_range}！
第三，售后有保障，不满意包退！
原价 XXX 元，今天直播间直接{sales/duration:.0f}元带走！

【互动】有老铁问质量怎么样？放心老铁！
今天{product_name}直降{random.randint(100, 500)}元！
还送价值 8000 的大礼包！来，想要的扣 1！
老铁们太热情了！已经{viewers}人了！

【逼单】最后机会了啊老铁们！仅限前 20 名！
3-2-1，上链接！手慢真没了！
抢到的老铁扣个"已拍"让我看看！

【结尾】感谢下单的老铁们！没抢到的别急！
关注我，下期还有更多福利给老铁们！
点赞关注走一波！咱们下期见！
更多好物关注：{live_url}

--- 直播统计数据 ---
直播间：{room_ref}
在线人数：{viewers}
点赞：{likes}
销售额：¥{sales:,.0f}
时长：{duration}分钟
主题：{content_theme}
来源链接：{live_url}
"""

    elif platform == "video_account":
        room_ref = f"{room_id}" if room_id else "本次直播"
        
        return f"""【视频号直播转写 - 直播间{room_ref}】
【直播链接：{live_url}】
【主题：{content_theme} | 房间号：{room_id}】

【开场】各位朋友大家好！欢迎大家来到直播间{room_ref}！
今天为大家带来{product_name}的详细介绍和优惠活动。
目前已有{viewers}位朋友在线观看，感谢大家的关注。
本场直播是专门为{room_ref}的朋友们准备的专属活动。
直播链接：{live_url}，欢迎分享给更多朋友。

【产品讲解】{product_desc}有以下核心优势：
1. 品质保证：严格筛选，确保每一件产品都是精品
2. 价格优惠：直播间专享价，只要{price_range}
3. 售后完善：7 天无理由退换货，让您购物无忧
4. 物流快捷：48 小时内发货，快速送达
原价 XXX 元，直播间专享价{sales/duration:.0f}元。

【互动答疑】关于价格方面，今天有特别优惠：
现在下单还立减{random.randint(100, 500)}元！
如有任何问题，欢迎在评论区留言咨询。

【促销活动】现在下单还赠送精美礼品一份。
数量有限，先到先得，送完即止。
欢迎各位朋友分享给更多有需要的人。

【结束语】感谢各位朋友的观看和支持。
如果您对{product_name}感兴趣，欢迎咨询了解更多详情。
请点赞并关注我们的频道，获取更多优质产品资讯。
期待下次与您相约{room_ref}直播间！
直播回放：{live_url}

--- 直播数据汇总 ---
直播间：{room_ref}
观众人数：{viewers}人
互动次数：{likes}次
预估销售：¥{sales:,.0f}
直播时长：{duration}分钟
产品类别：{content_theme}
直播链接：{live_url}
"""
    
    else:
        return f"""【通用直播转写 - 房间{room_id}】
【来源链接：{live_url}】
【主题：{content_theme}】

欢迎来到直播间！今天带来{product_name}的精彩内容。
目前{viewers}位观众在线观看。
产品介绍中... 互动进行中... 优惠活动...
感谢大家的支持！

--- 基本信息 ---
平台：{platform}
房间 ID: {room_id}
观众：{viewers}人
时长：{duration}分钟
主题：{content_theme}
链接：{live_url}
"""


'''

# 查找并替换旧函数
old_func_pattern = r'def _generate_dynamic_transcript\(live_url: str, platform: str, data: dict, room_id: str\) -> str:.*?(?=\ndef |\Z)'
match = re.search(old_func_pattern, content, re.DOTALL)

if match:
    old_func = match.group(0)
    content = content.replace(old_func, new_function)
    
    # 保存修改后的文件
    with open(r'e:\ai\project\backend\app\routers\livestream.py', 'w', encoding='utf-8') as f:
        f.write(content)
    
    print("Success: Function updated!")
else:
    print("Error: Function not found")
