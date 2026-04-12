"""
测试直播分析服务 - 验证大模型 API 调用
"""
import asyncio
import sys
sys.path.insert(0, 'e:\\ai\\project\\backend')

from app.database import SessionLocal
from app.models import User
from app.services.live_analysis_service import live_analysis_service


async def test_live_analysis():
    """测试直播分析功能"""
    db = SessionLocal()
    try:
        # 获取第一个用户
        user = db.query(User).first()
        if not user:
            print("[ERROR] 数据库中没有用户，请先创建用户")
            return
        
        print(f"[OK] 使用用户：{user.username} (ID: {user.id})")
        
        # 检查 AI 配置
        if not user.ai_config:
            print("[WARN] 用户未配置 AI API，将使用模拟分析")
        else:
            print(f"[OK] 已配置 AI API: {user.ai_config[0].get('provider', 'unknown')}")
        
        # 测试数据
        platform = "douyin"
        live_data = {
            "viewer_count": 1500,
            "like_count": 500,
            "comment_count": 80,
            "gift_count": 50,
            "new_follower_count": 30,
            "total_sales_amount": 25000,
            "product_click_count": 200,
            "share_count": 40,
            "duration_minutes": 90
        }
        
        transcript = """【抖音直播话术转写 - ID 为 123456 的直播间】
【直播链接：https://live.douyin.com/123456】
【主题：汽车销售 | 房间 ID: 123456】

【开场阶段】主播："家人们好！欢迎来到 ID 为 123456 的直播间！今天给大家带来精选座驾 123456 的超级福利！"
"目前已经有 1500 位家人在观看了，感谢大家的支持！"
"今天我们主要分享这款精选座驾，想了解的扣 1！"

【产品介绍】主播："这款精选座驾真的值得买！"
"第一，品质保证，2.0T 高功率发动机！"
"第二，性价比超高，价格只要 25 万！"
"第三，售后服务完善，放心购买！"

【互动环节】主播："家人们太热情了！已经 1500 人了！"
"今天精选座驾直降 3 万元！还送大礼包！"
"觉得这款座驾怎么样的？觉得好的扣 666！"
观众互动：（弹幕）"666" "想要！" "价格真香" "已下单"

【逼单成交】主播："好了家人们，重点来了！"
"仅限前 30 名下单！手慢无！"
"倒计时 3、2、1，上链接！"
观众互动：（弹幕）"已下单" "抢到了" "链接呢" "再来一波"

【结尾收尾】主播："感谢所有下单的家人们！"
"没抢到的关注我，下期还有更多福利！"
"记得点赞关注不迷路！我们下期见！"
"""
        
        print("\n[TEST] 开始测试大模型分析...")
        print(f"平台：{platform}")
        print(f"观看人数：{live_data['viewer_count']}")
        print(f"销售额：RMB {live_data['total_sales_amount']:,}")
        
        # 调用分析服务
        result = await live_analysis_service.analyze_live_stream(
            user=user,
            platform=platform,
            live_data=live_data,
            transcript=transcript,
            analysis_type="full"
        )
        
        print("\n[OK] 分析完成！")
        print(f"总体评分：{result.get('overall_score', 0)}/10")
        print(f"互动率：{result.get('interaction_rate', 0)}%")
        
        # 显示原始响应片段
        if 'metadata' in result and result['metadata']:
            llm_raw = result['metadata'].get('llm_raw_response', '')
            if llm_raw:
                print(f"\n[RAW] 大模型原始响应前 500 字符:")
                print(llm_raw[:500])
        print(f"维度评分:")
        dimensions = result.get('dimensions', {})
        print(f"  - 观众互动：{dimensions.get('audience_engagement', 0)}/10")
        print(f"  - 内容质量：{dimensions.get('content_quality', 0)}/10")
        print(f"  - 转化效果：{dimensions.get('conversion', 0)}/10")
        
        # 检查是否使用了大模型
        metadata = result.get('metadata', {})
        if metadata:
            print(f"\n[LLM] 大模型信息:")
            print(f"  模型：{metadata.get('model', 'unknown')}")
            print(f"  提供商：{metadata.get('provider', 'unknown')}")
            print(f"  耗时：{metadata.get('duration_ms', 0)}ms")
            print(f"  Tokens: {metadata.get('tokens_used', 0)}")
        else:
            print("\n[WARN] 使用的是模拟分析（未调用大模型 API）")
        
        # 显示高光时刻
        highlights = result.get('highlights', [])
        if highlights:
            print(f"\n[HIGHLIGHTS] 高光时刻 ({len(highlights)}个):")
            for h in highlights[:2]:
                print(f"  - {h.get('time', '')}: {h.get('description', '')}")
        
        # 显示改进建议
        print(f"\n[SUGGESTIONS] 改进建议:")
        print(f"  {result.get('content_suggestions', '')[:200]}...")
        
        print("\n[OK] 测试完成！")
        
    except Exception as e:
        print(f"\n[ERROR] 测试失败：{e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()


if __name__ == "__main__":
    asyncio.run(test_live_analysis())
