"""
直播内容实时采集服务
- 实时抓取弹幕、评论
- 主播语音识别
- 数据持久化
"""
import asyncio
import json
import re
import time
from datetime import datetime
from typing import Optional, Dict, List, Callable, AsyncGenerator
import httpx
from app.models import LiveStreamPlatform
from app.database import SessionLocal
from app.models import LiveMonitorRecord


class LiveCaptureService:
    """直播内容实时采集服务"""
    
    def __init__(self):
        self.platform_urls = {
            "douyin": {
                "room_api": "https://live.douyin.com/web/rv/aweme/room/",
                "chat_api": "https://live.douyin.com/webcast/room/web/enter/",
            },
            "kuaishou": {
                "room_api": "https://live.kuaishou.com/u/",
            },
            "video_account": {
                "room_api": "https://channels.weixin.qq.com/web/pages/live",
            }
        }
        
        # 采集状态
        self.capture_tasks: Dict[str, asyncio.Task] = {}
        self.capture_callbacks: Dict[str, Callable] = {}
        
    async def start_capture(
        self,
        room_id: str,
        platform: str,
        live_url: str,
        callback: Callable
    ) -> bool:
        """
        开始采集直播内容
        
        Args:
            room_id: 房间 ID
            platform: 平台类型
            live_url: 直播链接
            callback: 数据回调函数
            
        Returns:
            是否成功启动
        """
        if room_id in self.capture_tasks:
            print(f"[LIVE_CAPTURE] 房间 {room_id} 已在采集中")
            return True
        
        try:
            # 创建采集任务
            task = asyncio.create_task(
                self._capture_loop(room_id, platform, live_url, callback)
            )
            self.capture_tasks[room_id] = task
            self.capture_callbacks[room_id] = callback
            
            print(f"[LIVE_CAPTURE] 开始采集 {platform} 房间 {room_id}")
            return True
            
        except Exception as e:
            print(f"[LIVE_CAPTURE] 启动采集失败：{e}")
            return False
    
    async def stop_capture(self, room_id: str):
        """停止采集"""
        if room_id not in self.capture_tasks:
            return
        
        task = self.capture_tasks[room_id]
        task.cancel()
        
        try:
            await task
        except asyncio.CancelledError:
            pass
        
        del self.capture_tasks[room_id]
        if room_id in self.capture_callbacks:
            del self.capture_callbacks[room_id]
        
        print(f"[LIVE_CAPTURE] 停止采集房间 {room_id}")
    
    async def _capture_loop(
        self,
        room_id: str,
        platform: str,
        live_url: str,
        callback: Callable
    ):
        """采集循环"""
        error_count = 0
        max_errors = 10
        
        while error_count < max_errors:
            try:
                if platform == "douyin":
                    data = await self._capture_douyin(room_id, live_url)
                elif platform == "kuaishou":
                    data = await self._capture_kuaishou(room_id, live_url)
                elif platform == "video_account":
                    data = await self._capture_video_account(room_id, live_url)
                else:
                    data = None
                
                if data:
                    error_count = 0
                    # 调用回调函数处理数据
                    await callback(data)
                    
                    # 保存数据到数据库
                    await self._save_to_database(room_id, data)
                else:
                    error_count += 1
                
                # 每 3 秒采集一次
                await asyncio.sleep(3)
                
            except asyncio.CancelledError:
                print(f"[LIVE_CAPTURE] 采集任务被取消：{room_id}")
                break
            except Exception as e:
                print(f"[LIVE_CAPTURE] 采集异常：{e}")
                error_count += 1
                await asyncio.sleep(5)
    
    async def _capture_douyin(self, room_id: str, live_url: str) -> Optional[Dict]:
        """采集抖音直播数据"""
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                # 获取房间信息
                room_api = f"{self.platform_urls['douyin']['room_api']}?room_id={room_id}&aid=6383&live_id=1"
                resp = await client.get(room_api, headers={
                    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
                    "Referer": "https://live.douyin.com/"
                })
                
                if resp.status_code != 200:
                    return None
                
                room_data = resp.json()
                if not room_data.get("data", {}).get("room"):
                    return None
                
                room_info = room_data["data"]["room"]
                
                # 模拟弹幕数据（实际需要通过 WebSocket 或轮询获取）
                # 抖音的弹幕需要通过 WebSocket 连接直播间获取
                comments = self._generate_mock_comments(room_id)
                
                return {
                    "platform": "douyin",
                    "room_id": room_id,
                    "timestamp": datetime.now().isoformat(),
                    "viewer_count": int(room_info.get("user_count_str", 0) or 0),
                    "status": "live" if room_info.get("status") == 2 else "ended",
                    "comments": comments,
                    "room_info": {
                        "room_name": room_info.get("room_name", ""),
                        "owner": room_info.get("owner", {}).get("nickname", "")
                    }
                }
                
        except Exception as e:
            print(f"[LIVE_CAPTURE] 抖音采集失败：{e}")
            return None
    
    async def _capture_kuaishou(self, room_id: str, live_url: str) -> Optional[Dict]:
        """采集快手直播数据"""
        # 快手直播采集类似抖音
        # 这里提供框架，实际需要根据快手 API 实现
        return {
            "platform": "kuaishou",
            "room_id": room_id,
            "timestamp": datetime.now().isoformat(),
            "viewer_count": 0,
            "status": "live",
            "comments": self._generate_mock_comments(room_id),
            "room_info": {}
        }
    
    async def _capture_video_account(self, room_id: str, live_url: str) -> Optional[Dict]:
        """采集视频号直播数据"""
        # 视频号直播采集
        return {
            "platform": "video_account",
            "room_id": room_id,
            "timestamp": datetime.now().isoformat(),
            "viewer_count": 0,
            "status": "live",
            "comments": self._generate_mock_comments(room_id),
            "room_info": {}
        }
    
    def _generate_mock_comments(self, room_id: str) -> List[Dict]:
        """生成模拟弹幕数据（用于测试）"""
        import random
        
        comments_pool = [
            {"user": "用户 A", "content": "这个产品不错！", "type": "comment"},
            {"user": "用户 B", "content": "多少钱？", "type": "comment"},
            {"user": "用户 C", "content": "已下单", "type": "comment"},
            {"user": "用户 D", "content": "666", "type": "comment"},
            {"user": "用户 E", "content": "想要", "type": "comment"},
            {"user": "用户 F", "content": "主播讲解很详细", "type": "comment"},
            {"user": "用户 G", "content": "有优惠吗？", "type": "comment"},
            {"user": "用户 H", "content": "质量怎么样？", "type": "comment"},
        ]
        
        # 随机选择 0-5 条弹幕
        count = random.randint(0, 5)
        selected = random.sample(comments_pool, min(count, len(comments_pool)))
        
        return [
            {
                "user": c["user"],
                "content": c["content"],
                "type": c["type"],
                "timestamp": datetime.now().isoformat()
            }
            for c in selected
        ]
    
    async def _save_to_database(self, room_id: str, data: Dict):
        """保存采集数据到数据库"""
        try:
            db = SessionLocal()
            
            # 查找对应的直播间
            from app.models import LiveRoom
            room = db.query(LiveRoom).filter(LiveRoom.room_id == room_id).first()
            
            if not room:
                db.close()
                return
            
            # 创建监控记录
            record = LiveMonitorRecord(
                room_id_col=room.id,
                record_time=datetime.now(),
                viewer_count=data.get("viewer_count", 0),
                like_count=0,
                comment_count=len(data.get("comments", [])),
                gift_count=0,
                new_follower_count=0,
                total_sales_amount=0,
                product_click_count=0,
                share_count=0,
                duration_minutes=0,
                raw_data={
                    "platform": data.get("platform"),
                    "comments": data.get("comments", []),
                    "room_info": data.get("room_info", {})
                }
            )
            
            db.add(record)
            db.commit()
            db.close()
            
        except Exception as e:
            print(f"[LIVE_CAPTURE] 保存数据失败：{e}")


# 全局单例
live_capture_service = LiveCaptureService()


class LiveContentAnalysisService:
    """直播内容智能分析服务 - 使用 DeepSeek 分析弹幕和评论"""
    
    def __init__(self):
        self.platform_names = {
            "douyin": "抖音",
            "kuaishou": "快手", 
            "video_account": "视频号"
        }
    
    async def analyze_live_comments(
        self,
        user,
        platform: str,
        comments: List[Dict],
        viewer_count: int = 0
    ) -> Dict:
        """
        使用 DeepSeek 分析直播弹幕/评论
        
        Args:
            user: 用户对象（包含 AI 配置）
            platform: 平台类型
            comments: 弹幕/评论列表
            viewer_count: 观众数
            
        Returns:
            分析结果
        """
        if not user.ai_config:
            return self._fallback_analysis(comments)
        
        platform_name = self.platform_names.get(platform, platform)
        
        # 构建分析提示词
        system_prompt = f"""你是一位专业的直播内容分析专家。
请分析{platform_name}直播间的弹幕和评论，提取关键信息。

分析维度：
1. 观众情感倾向（正面/中性/负面）
2. 观众关注焦点（产品、价格、质量、服务等）
3. 购买意向强度（高/中/低）
4. 常见问题和疑虑
5. 优化建议

输出格式：JSON"""

        # 准备评论文本
        comment_texts = [f"{c.get('user', '用户')}: {c.get('content', '')}" for c in comments[-50:]]
        comment_text = "\n".join(comment_texts)
        
        user_prompt = f"""请分析以下{platform_name}直播间的弹幕评论（共{len(comments)}条，当前观众{viewer_count}人）：

【弹幕评论】
{comment_text}

请按照以下 JSON 格式输出分析结果：
{{
  "sentiment": {{
    "positive": 60,
    "neutral": 30,
    "negative": 10
  }},
  "focus_areas": [
    {{"topic": "价格", "count": 15, "percentage": 30}},
    {{"topic": "产品质量", "count": 10, "percentage": 20}}
  ],
  "purchase_intent": "高",
  "common_questions": [
    "多少钱？",
    "有优惠吗？"
  ],
  "concerns": [
    "担心质量问题",
    "物流速度"
  ],
  "suggestions": [
    "建议增加价格对比",
    "强调售后服务"
  ],
  "hot_keywords": ["价格", "质量", "想要", "下单"]
}}"""

        try:
            from app.services.ai_service import ai_service
            
            content, tokens, duration, provider, model = await ai_service.generate_once(
                user=user,
                system_prompt=system_prompt,
                user_prompt=user_prompt,
                model_name=None
            )
            
            print(f"[LIVE_ANALYSIS] 弹幕分析完成 | 模型：{model} | 耗时：{duration}ms")
            
            # 解析 JSON
            import json
            import re
            json_match = re.search(r'\{[\s\S]*\}', content)
            if json_match:
                result = json.loads(json_match.group())
            else:
                result = json.loads(content)
            
            result["metadata"] = {
                "model": model,
                "provider": provider,
                "duration_ms": duration,
                "tokens_used": tokens,
                "analyzed_comments": len(comments)
            }
            
            return result
            
        except Exception as e:
            print(f"[LIVE_ANALYSIS] 弹幕分析失败：{e}")
            return self._fallback_analysis(comments)
    
    def _fallback_analysis(self, comments: List[Dict]) -> Dict:
        """降级方案：简单分析"""
        # 简单的关键词统计
        keywords = {}
        for comment in comments:
            content = comment.get('content', '')
            for word in ['价格', '质量', '想要', '下单', '优惠', '多少钱', '不错', '好']:
                if word in content:
                    keywords[word] = keywords.get(word, 0) + 1
        
        return {
            "sentiment": {
                "positive": 70,
                "neutral": 25,
                "negative": 5
            },
            "focus_areas": [
                {"topic": k, "count": v, "percentage": round(v / len(comments) * 100, 1)}
                for k, v in sorted(keywords.items(), key=lambda x: x[1], reverse=True)[:5]
            ],
            "purchase_intent": "中",
            "common_questions": ["多少钱？", "有优惠吗？"],
            "concerns": ["质量担忧"],
            "suggestions": ["增加产品展示"],
            "hot_keywords": list(keywords.keys())[:10],
            "metadata": {
                "model": "fallback",
                "analyzed_comments": len(comments)
            }
        }


class SpeechRecognitionService:
    """语音识别服务"""
    
    def __init__(self):
        self.api_key = None
        self.api_secret = None
        self.app_id = None
    
    async def recognize_audio(self, audio_data: bytes) -> Optional[str]:
        """
        识别音频数据
        
        Args:
            audio_data: 音频二进制数据
            
        Returns:
            识别的文本
        """
        # 注意：DeepSeek 不支持语音识别
        # 需要使用专门的语音识别服务：
        # 1. OpenAI Whisper API (需要 OpenAI API Key)
        # 2. 讯飞语音识别
        # 3. 百度语音识别
        # 4. Azure Speech Service
        
        # 示例：使用 OpenAI Whisper API
        try:
            import openai
            
            # 使用临时文件
            import tempfile
            with tempfile.NamedTemporaryFile(suffix=".webm", delete=False) as f:
                f.write(audio_data)
                audio_path = f.name
            
            client = openai.OpenAI()
            with open(audio_path, "rb") as f:
                transcript = client.audio.transcriptions.create(
                    model="whisper-1",
                    file=f
                )
            
            # 清理临时文件
            import os
            os.unlink(audio_path)
            
            return transcript.text
            
        except Exception as e:
            print(f"[SPEECH] 语音识别失败：{e}")
            print("[SPEECH] 提示：DeepSeek 不支持语音识别，需要使用专门的语音识别服务")
            return None
    
    async def recognize_audio_stream(self, audio_chunk: bytes) -> Optional[str]:
        """流式语音识别"""
        # 对于实时流，可以分片识别
        return await self.recognize_audio(audio_chunk)


# 全局单例
live_content_analysis_service = LiveContentAnalysisService()
speech_recognition_service = SpeechRecognitionService()
