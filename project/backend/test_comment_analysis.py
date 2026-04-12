"""
测试弹幕分析功能 - 使用 DeepSeek
"""
import asyncio
import sys
sys.path.insert(0, 'e:\\ai\\project\\backend')

from app.database import SessionLocal
from app.models import User
from app.services.live_capture_service import live_content_analysis_service


async def test_comment_analysis():
    """测试弹幕分析功能"""
    db = SessionLocal()
    try:
        # 获取第一个用户
        user = db.query(User).first()
        if not user:
            print("[ERROR] 数据库中没有用户")
            return
        
        print(f"[OK] 使用用户：{user.username} (ID: {user.id})")
        
        if not user.ai_config:
            print("[WARN] 用户未配置 AI API，将使用模拟分析")
        else:
            print(f"[OK] 已配置 AI API: {user.ai_config[0].get('provider', 'unknown')}")
        
        # 测试数据 - 模拟弹幕
        platform = "douyin"
        comments = [
            {"user": "用户 A", "content": "这个产品不错！", "type": "comment"},
            {"user": "用户 B", "content": "多少钱？", "type": "comment"},
            {"user": "用户 C", "content": "已下单", "type": "comment"},
            {"user": "用户 D", "content": "666", "type": "comment"},
            {"user": "用户 E", "content": "想要", "type": "comment"},
            {"user": "用户 F", "content": "主播讲解很详细", "type": "comment"},
            {"user": "用户 G", "content": "有优惠吗？", "type": "comment"},
            {"user": "用户 H", "content": "质量怎么样？", "type": "comment"},
            {"user": "用户 I", "content": "价格有点贵", "type": "comment"},
            {"user": "用户 J", "content": "已抢到了！", "type": "comment"},
            {"user": "用户 K", "content": "质量不错，买过", "type": "comment"},
            {"user": "用户 L", "content": "还有优惠吗？", "type": "comment"},
            {"user": "用户 M", "content": "想要黑色的", "type": "comment"},
            {"user": "用户 N", "content": "发货快吗？", "type": "comment"},
            {"user": "用户 O", "content": "好评！", "type": "comment"},
        ]
        
        print(f"\n[TEST] 开始分析弹幕...")
        print(f"平台：{platform}")
        print(f"弹幕数：{len(comments)}")
        
        # 调用分析服务
        result = await live_content_analysis_service.analyze_live_comments(
            user=user,
            platform=platform,
            comments=comments,
            viewer_count=1500
        )
        
        print("\n[OK] 分析完成！")
        print(f"\n[RESULT] 情感分析:")
        sentiment = result.get('sentiment', {})
        print(f"  正面：{sentiment.get('positive', 0)}%")
        print(f"  中性：{sentiment.get('neutral', 0)}%")
        print(f"  负面：{sentiment.get('negative', 0)}%")
        
        print(f"\n[RESULT] 关注焦点:")
        focus_areas = result.get('focus_areas', [])
        for area in focus_areas[:3]:
            print(f"  - {area.get('topic')}: {area.get('count')}次 ({area.get('percentage')}%)")
        
        print(f"\n[RESULT] 购买意向：{result.get('purchase_intent', '未知')}")
        
        print(f"\n[RESULT] 常见问题:")
        for q in result.get('common_questions', [])[:3]:
            print(f"  - {q}")
        
        print(f"\n[RESULT] 用户担忧:")
        for c in result.get('concerns', [])[:3]:
            print(f"  - {c}")
        
        print(f"\n[RESULT] 优化建议:")
        for s in result.get('suggestions', [])[:3]:
            print(f"  - {s}")
        
        print(f"\n[RESULT] 热词:")
        hot_keywords = result.get('hot_keywords', [])
        print(f"  {', '.join(hot_keywords[:10])}")
        
        # 显示元数据
        metadata = result.get('metadata', {})
        if metadata:
            print(f"\n[METADATA] 分析信息:")
            print(f"  模型：{metadata.get('model', 'unknown')}")
            print(f"  耗时：{metadata.get('duration_ms', 0)}ms")
            print(f"  分析弹幕数：{metadata.get('analyzed_comments', 0)}")
        
        print("\n[OK] 测试完成！")
        
    except Exception as e:
        print(f"\n[ERROR] 测试失败：{e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()


if __name__ == "__main__":
    asyncio.run(test_comment_analysis())
