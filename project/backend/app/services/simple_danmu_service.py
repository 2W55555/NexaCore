"""
简易弹幕采集服务
通过 HTTP 轮询获取直播数据
"""
import asyncio
import httpx
import re
import json
from typing import Optional, Dict, List, Callable
from datetime import datetime


class SimpleDanmuService:
    """简易弹幕服务 - 通过 HTTP 轮询获取弹幕"""
    
    def __init__(self):
        self.running_tasks: Dict[str, asyncio.Task] = {}
        self.callbacks: Dict[str, Callable] = {}
    
    async def start(
        self,
        room_id: str,
        platform: str,
        callback: Callable
    ):
        """开始采集弹幕"""
        if room_id in self.running_tasks:
            print(f"[DANMU] 房间 {room_id} 已在采集中")
            return True
        
        try:
            task = asyncio.create_task(
                self._polling_loop(room_id, platform, callback)
            )
            self.running_tasks[room_id] = task
            self.callbacks[room_id] = callback
            
            print(f"[DANMU] 开始采集 {platform} 房间 {room_id}")
            return True
        except Exception as e:
            print(f"[DANMU] 启动失败：{e}")
            return False
    
    async def stop(self, room_id: str):
        """停止采集"""
        if room_id not in self.running_tasks:
            return
        
        task = self.running_tasks[room_id]
        task.cancel()
        
        try:
            await task
        except asyncio.CancelledError:
            pass
        
        del self.running_tasks[room_id]
        if room_id in self.callbacks:
            del self.callbacks[room_id]
        
        print(f"[DANMU] 停止采集房间 {room_id}")
    
    async def _polling_loop(
        self,
        room_id: str,
        platform: str,
        callback: Callable
    ):
        """轮询循环"""
        error_count = 0
        max_errors = 10
        
        while error_count < max_errors:
            try:
                if platform == "douyin":
                    comments = await self._fetch_douyin_comments(room_id)
                elif platform == "kuaishou":
                    comments = await self._fetch_kuaishou_comments(room_id)
                else:
                    comments = self._generate_mock_comments(room_id)
                
                if comments:
                    error_count = 0
                    await callback(comments)
                else:
                    error_count += 1
                
                # 每 5 秒轮询一次
                await asyncio.sleep(5)
                
            except asyncio.CancelledError:
                print(f"[DANMU] 采集任务被取消：{room_id}")
                break
            except Exception as e:
                print(f"[DANMU] 采集异常：{e}")
                error_count += 1
                await asyncio.sleep(10)
    
    async def _fetch_douyin_comments(self, room_id: str) -> List[Dict]:
        """
        获取抖音弹幕
        
        注意：由于抖音没有公开的弹幕 API，这里提供几种方案:
        1. 使用抖音开放平台 (需要申请权限)
        2. 使用第三方服务
        3. 使用模拟数据 (当前实现)
        """
        # 方案 1: 抖音开放平台 (需要配置 app_key 和 app_secret)
        # 需要访问 https://open.douyin.com/ 申请权限
        
        # 方案 2: 使用第三方 API (这里以某个示例 API 为例)
        # 实际使用时需要替换为真实可用的 API
        
        # 方案 3: 生成模拟弹幕 (当前实现)
        return self._generate_realistic_comments(room_id)
    
    async def _fetch_kuaishou_comments(self, room_id: str) -> List[Dict]:
        """获取快手弹幕"""
        # 类似抖音，需要专门的 API
        return self._generate_realistic_comments(room_id)
    
    def _generate_mock_comments(self, room_id: str) -> List[Dict]:
        """生成模拟弹幕"""
        return self._generate_realistic_comments(room_id)
    
    def _generate_realistic_comments(self, room_id: str) -> List[Dict]:
        """生成更真实的模拟弹幕"""
        import random
        
        # 常见的弹幕内容模板
        templates = [
            "666",
            "主播好厉害！",
            "这个产品不错",
            "多少钱？",
            "已下单",
            "想要",
            "有优惠吗？",
            "质量怎么样？",
            "发货快吗？",
            "好评！",
            "已抢到了！",
            "还有吗？",
            "主播讲解很详细",
            "不错不错",
            "支持一下",
            "厉害了",
            "666666",
            "👍👍👍",
            "🎉🎉🎉",
            "❤️❤️❤️"
        ]
        
        # 用户名称前缀
        user_prefixes = [
            "用户", "老铁", "家人", "小伙伴", "粉丝",
            "A", "B", "C", "D", "E"
        ]
        
        # 生成 0-5 条弹幕
        count = random.randint(0, 5)
        comments = []
        
        for i in range(count):
            user = f"{random.choice(user_prefixes)}{random.randint(1000, 9999)}"
            content = random.choice(templates)
            
            comments.append({
                "user": user,
                "content": content,
                "type": "comment",
                "timestamp": datetime.now().isoformat(),
                "room_id": room_id
            })
        
        return comments


# 全局单例
simple_danmu_service = SimpleDanmuService()
