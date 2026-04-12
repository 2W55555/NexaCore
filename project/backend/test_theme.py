from app.routers.livestream import _generate_dynamic_transcript

# 测试不同主题的 URL
test_cases = [
    ("https://live.douyin.com/car123", "douyin", "汽车销售"),
    ("https://live.douyin.com/beauty456", "douyin", "美妆护肤"),
    ("https://live.douyin.com/food789", "douyin", "美食特产"),
    ("https://kuaishou.com/fashion123", "kuaishou", "服装穿搭"),
    ("https://channels.weixin.qq.com/goods456", "video_account", "精选好物"),
]

for url, platform, expected_theme in test_cases:
    print(f"\n{'='*80}")
    print(f"测试：{url}")
    print(f"预期主题：{expected_theme}")
    print('='*80)
    result = _generate_dynamic_transcript(url, platform, {"viewer_count": 5000}, "TEST123")
    
    # 提取主题行
    for line in result.split('\n'):
        if '主题' in line or '直播链接' in line:
            print(line)
    print()
