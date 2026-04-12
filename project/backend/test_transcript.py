# 更新直播转写生成函数
import sys
sys.path.insert(0, r'e:\ai\project\backend')

from app.routers.livestream import _generate_dynamic_transcript

# 测试不同 URL 的输出
test_urls = [
    "https://live.douyin.com/123456",
    "https://live.douyin.com/789012", 
    "https://kuaishou.com/test123",
    "https://channels.weixin.qq.com/abc456"
]

for url in test_urls:
    print(f"\n{'='*80}")
    print(f"测试 URL: {url}")
    print('='*80)
    result = _generate_dynamic_transcript(url, "douyin", {"viewer_count": 5000}, "123456")
    print(result[:500])  # 只打印前 500 字符
