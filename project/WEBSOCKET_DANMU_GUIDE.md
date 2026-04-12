# WebSocket 真实弹幕接入指南

## 📡 概述

本文档详细说明如何通过 WebSocket 获取真实弹幕数据，并实现实时 AI 分析。

---

## 🎯 三种接入方案

### 方案 1: 抖音开放平台 (官方推荐) ⭐⭐⭐⭐⭐
**优点**: 官方 API，稳定可靠  
**缺点**: 需要申请权限，审核周期 3-7 天

### 方案 2: 第三方弹幕库 (快速上手) ⭐⭐⭐⭐
**优点**: 无需申请，立即可用  
**缺点**: 依赖第三方项目维护

### 方案 3: 模拟数据 (开发测试) ⭐⭐
**优点**: 无需配置，用于测试  
**缺点**: 数据不真实

---

## 🚀 方案 1: 抖音开放平台接入

### 步骤 1: 申请权限

1. 访问 [抖音开放平台](https://open.douyin.com/)
2. 注册开发者账号
3. 创建应用，获取 `app_key` 和 `app_secret`
4. 申请"直播间弹幕"权限
5. 等待审核 (3-7 个工作日)

### 步骤 2: 配置后端

安装依赖:
```bash
pip install websockets
```

创建弹幕服务 (`app/services/douyin_websocket.py`):

```python
import asyncio
import websockets
import json
from typing import List, Dict, Callable, Optional
from datetime import datetime

class DouyinWebSocketService:
    """抖音 WebSocket 弹幕服务"""
    
    def __init__(self, app_key: str, app_secret: str):
        self.app_key = app_key
        self.app_secret = app_secret
        self.ws_url = "wss://websocket.douyin.com/webcast/v1"
        self.websocket: Optional[websockets.WebSocketClientProtocol] = None
        self.running = False
        self.callback: Optional[Callable] = None
    
    async def connect(self, room_id: str, callback: Callable):
        """连接到直播间"""
        self.callback = callback
        self.running = True
        
        try:
            # 构建鉴权参数
            auth_params = {
                "app_key": self.app_key,
                "app_secret": self.app_secret,
                "room_id": room_id,
                "timestamp": int(datetime.now().timestamp())
            }
            
            # 连接 WebSocket
            async with websockets.connect(self.ws_url) as websocket:
                self.websocket = websocket
                
                # 发送鉴权消息
                auth_msg = {
                    "type": "auth",
                    "params": auth_params
                }
                await websocket.send(json.dumps(auth_msg))
                
                # 订阅弹幕事件
                subscribe_msg = {
                    "type": "subscribe",
                    "events": ["comment", "gift", "like"]
                }
                await websocket.send(json.dumps(subscribe_msg))
                
                # 监听消息
                while self.running:
                    try:
                        message = await asyncio.wait_for(
                            websocket.recv(),
                            timeout=30.0
                        )
                        data = json.loads(message)
                        
                        # 处理弹幕消息
                        if data.get("type") == "comment":
                            comments = self._parse_comments(data.get("data", []))
                            if self.callback:
                                await self.callback(comments)
                        
                        # 处理心跳
                        elif data.get("type") == "heartbeat":
                            await self._send_heartbeat()
                    
                    except asyncio.TimeoutError:
                        # 发送心跳
                        await self._send_heartbeat()
                        continue
        
        except Exception as e:
            print(f"[DouyinWebSocket] 连接错误：{e}")
            self.running = False
    
    def _parse_comments(self, raw_comments: List[Dict]) -> List[Dict]:
        """解析弹幕数据"""
        comments = []
        for item in raw_comments:
            comments.append({
                "user": item.get("user", {}).get("nickname", "未知用户"),
                "content": item.get("content", ""),
                "type": "comment",
                "timestamp": datetime.now().isoformat(),
                "user_id": item.get("user", {}).get("id", ""),
                "ip": item.get("ip", "")  # 部分地区
            })
        return comments
    
    async def _send_heartbeat(self):
        """发送心跳"""
        if self.websocket:
            try:
                await self.websocket.send(json.dumps({"type": "heartbeat"}))
            except:
                pass
    
    async def disconnect(self):
        """断开连接"""
        self.running = False
        if self.websocket:
            await self.websocket.close()


# 全局单例
douyin_ws_service = None
```

### 步骤 3: 集成到采集服务

修改 `app/services/live_capture_service.py`:

```python
class LiveCaptureService:
    def __init__(self):
        # ... 现有代码 ...
        self.douyin_ws: Optional[DouyinWebSocketService] = None
    
    async def start_capture(self, room_id: str, platform: str, live_url: str, callback: Callable):
        """开始采集"""
        if platform == "douyin":
            # 使用抖音官方 WebSocket
            if settings.DOUYIN_APP_KEY and settings.DOUYIN_APP_SECRET:
                self.douyin_ws = DouyinWebSocketService(
                    settings.DOUYIN_APP_KEY,
                    settings.DOUYIN_APP_SECRET
                )
                
                # 定义弹幕回调
                async def on_comments(comments: List[Dict]):
                    # 获取房间数据
                    room_data = await self._get_room_info(room_id, platform)
                    if room_data:
                        room_data["comments"] = comments
                        await callback(room_data)
                
                # 启动 WebSocket 连接
                asyncio.create_task(
                    self.douyin_ws.connect(room_id, on_comments)
                )
                return True
        
        # 其他平台或无配置时使用 HTTP 轮询
        return await self._start_http_capture(room_id, platform, live_url, callback)
```

---

## 🚀 方案 2: 第三方弹幕库 (推荐项目)

### 使用 DouyinLiveRecorder

这是一个开源的抖音直播录制工具，支持获取弹幕:

GitHub: https://github.com/ihmily/DouyinLiveRecorder

### 步骤 1: 安装

```bash
# 克隆项目
git clone https://github.com/ihmily/DouyinLiveRecorder.git
cd DouyinLiveRecorder

# 安装依赖
pip install -r requirements.txt
```

### 步骤 2: 运行弹幕服务

```bash
# 运行弹幕 WebSocket 服务
python run_websocket_server.py --room_id 123456789
```

### 步骤 3: 连接到弹幕服务

创建服务 (`app/services/third_party_danmu.py`):

```python
import asyncio
import websockets
import json
from typing import List, Dict, Callable, Optional
from datetime import datetime

class ThirdPartyDanmuService:
    """第三方弹幕服务 (DouyinLiveRecorder)"""
    
    def __init__(self):
        self.ws_url = "ws://localhost:8888/danmu"  # 第三方服务地址
        self.websocket: Optional[websockets.WebSocketClientProtocol] = None
        self.running = False
        self.callback: Optional[Callable] = None
    
    async def connect(self, room_id: str, callback: Callable):
        """连接到弹幕服务"""
        self.callback = callback
        self.running = True
        
        try:
            async with websockets.connect(self.ws_url) as websocket:
                self.websocket = websocket
                
                # 订阅房间
                subscribe_msg = {
                    "action": "subscribe",
                    "room_id": room_id
                }
                await websocket.send(json.dumps(subscribe_msg))
                
                # 监听消息
                while self.running:
                    try:
                        message = await asyncio.wait_for(
                            websocket.recv(),
                            timeout=30.0
                        )
                        data = json.loads(message)
                        
                        # 解析弹幕
                        if data.get("type") == "danmaku":
                            comment = {
                                "user": data.get("nickname", "未知用户"),
                                "content": data.get("content", ""),
                                "type": "comment",
                                "timestamp": datetime.now().isoformat()
                            }
                            if self.callback:
                                await self.callback([comment])
                    
                    except asyncio.TimeoutError:
                        continue
        
        except Exception as e:
            print(f"[ThirdPartyDanmu] 连接错误：{e}")
            self.running = False
    
    async def disconnect(self):
        """断开连接"""
        self.running = False
        if self.websocket:
            await self.websocket.close()


# 全局单例
third_party_danmu_service = ThirdPartyDanmuService()
```

---

## 🚀 方案 3: 前端直接连接 (简单方案)

### 前端直接连接第三方弹幕服务

在 Vue 组件中直接连接:

```vue
<script setup lang="ts">
const ws = ref<WebSocket | null>(null)
const comments = ref<any[]>([])

// 连接弹幕服务
function connectDanmu(roomId: string) {
  // 使用第三方弹幕 WebSocket 服务
  ws.value = new WebSocket(`ws://localhost:8888/danmu`)
  
  ws.value.onopen = () => {
    console.log('✅ 弹幕服务已连接')
    
    // 订阅房间
    ws.value?.send(JSON.stringify({
      action: 'subscribe',
      room_id: roomId
    }))
  }
  
  ws.value.onmessage = (event) => {
    const data = JSON.parse(event.data)
    
    if (data.type === 'danmaku') {
      const comment = {
        user: data.nickname,
        content: data.content,
        type: 'comment',
        timestamp: new Date().toISOString()
      }
      
      comments.value.push(comment)
      
      // 积累到 20 条弹幕时进行分析
      if (comments.value.length >= 20) {
        analyzeComments(comments.value)
        comments.value = [] // 清空
      }
    }
  }
  
  ws.value.onerror = (error) => {
    console.error('❌ 弹幕连接错误:', error)
  }
  
  ws.value.onclose = () => {
    console.log('🔌 弹幕服务已断开')
  }
}

// 分析弹幕
async function analyzeComments(commentList: any[]) {
  try {
    const response = await api.post('/livestream/capture/analyze-comments', {
      room_id: selectedRoomId.value,
      comments: commentList,
      viewer_count: 1500
    })
    
    if (response.success) {
      analysisResult.value = response.data
    }
  } catch (error) {
    console.error('分析失败:', error)
  }
}

// 页面卸载时断开连接
onUnmounted(() => {
  if (ws.value) {
    ws.value.close()
  }
})
</script>
```

---

## 📊 完整的实时分析流程

### 架构图

```
┌─────────────┐
│ 抖音直播间 │
└──────┬──────┘
       │
       │ WebSocket
       │ (弹幕数据)
       ↓
┌─────────────────────┐
│ 弹幕采集服务         │
│ - 抖音官方 API       │
│ - 或第三方库         │
└──────┬──────────────┘
       │
       │ 推送弹幕
       │ (每 3-5 秒)
       ↓
┌─────────────────────┐
│ 前端 Vue 组件        │
│ - 积累弹幕 (20-50 条) │
│ - 调用分析 API       │
└──────┬──────────────┘
       │
       │ POST /analyze-comments
       │
       ↓
┌─────────────────────┐
│ DeepSeek AI         │
│ - 情感分析          │
│ - 关注焦点          │
│ - 购买意向          │
└──────┬──────────────┘
       │
       │ 返回分析结果
       │
       ↓
┌─────────────────────┐
│ 前端展示分析结果     │
│ - 情感进度条        │
│ - 热词云            │
│ - 优化建议          │
└─────────────────────┘
```

### 代码实现

#### 前端完整示例 (`LiveStream.vue`):

```vue
<script setup lang="ts">
const ws = ref<WebSocket | null>(null)
const showCommentAnalysis = ref(false)
const analyzingComments = ref(false)
const analysisResult = ref<any>(null)
const commentBuffer = ref<any[]>([])
const selectedRoomId = ref<number | null>(null)

// 连接 WebSocket 获取真实弹幕
function connectRealTimeDanmu(roomId: string) {
  // 方案 1: 连接后端 WebSocket
  ws.value = new WebSocket(`ws://localhost:8000/api/livestream/ws/live/${roomId}`)
  
  // 方案 2: 连接第三方弹幕服务
  // ws.value = new WebSocket(`ws://localhost:8888/danmu`)
  
  ws.value.onopen = () => {
    console.log('✅ WebSocket 已连接')
    
    // 如果是第三方服务，需要订阅
    if (ws.value?.url.includes('8888')) {
      ws.value.send(JSON.stringify({
        action: 'subscribe',
        room_id: roomId
      }))
    }
  }
  
  ws.value.onmessage = (event) => {
    const message = JSON.parse(event.data)
    
    // 处理后端推送的数据
    if (message.type === 'live_data' && message.data) {
      const comments = message.data.comments || []
      
      // 积累弹幕
      commentBuffer.value.push(...comments)
      
      // 每 20 条弹幕分析一次
      if (commentBuffer.value.length >= 20) {
        analyzeComments(commentBuffer.value.slice(-50)) // 只分析最新 50 条
        commentBuffer.value = [] // 清空缓冲
      }
    }
    
    // 处理第三方弹幕
    if (message.type === 'danmaku') {
      const comment = {
        user: message.nickname,
        content: message.content,
        type: 'comment',
        timestamp: new Date().toISOString()
      }
      
      commentBuffer.value.push(comment)
      
      if (commentBuffer.value.length >= 20) {
        analyzeComments(commentBuffer.value.slice(-50))
        commentBuffer.value = []
      }
    }
  }
  
  ws.value.onerror = (error) => {
    console.error('❌ WebSocket 错误:', error)
  }
  
  ws.value.onclose = () => {
    console.log('🔌 WebSocket 已断开')
  }
}

// 分析弹幕
async function analyzeComments(commentList: any[]) {
  if (!selectedRoomId.value) return
  
  analyzingComments.value = true
  
  try {
    const response = await api.post('/livestream/capture/analyze-comments', {
      room_id: selectedRoomId.value,
      comments: commentList,
      viewer_count: 1500
    })
    
    if (response.success) {
      analysisResult.value = response.data
    }
  } catch (error: any) {
    ElMessage.error('分析失败：' + error.message)
  } finally {
    analyzingComments.value = false
  }
}

// 页面卸载时清理
onUnmounted(() => {
  if (ws.value) {
    ws.value.close()
    ws.value = null
  }
  commentBuffer.value = []
})
</script>
```

---

## ⚙️ 配置说明

### 环境变量 (.env)

```bash
# 抖音开放平台配置
DOUYIN_APP_KEY=your_app_key
DOUYIN_APP_SECRET=your_app_secret

# 第三方弹幕服务配置
DANMU_WS_URL=ws://localhost:8888/danmu

# 分析配置
COMMENT_ANALYSIS_THRESHOLD=20  # 积累多少条弹幕开始分析
COMMENT_ANALYSIS_MAX=50        # 最多分析多少条
ANALYSIS_INTERVAL=300          # 分析间隔 (秒)
```

---

## 🧪 测试步骤

### 1. 测试 WebSocket 连接

```bash
# 使用 wscat 测试
wscat -c ws://localhost:8000/api/livestream/ws/live/123

# 发送心跳
{"type": "ping"}

# 应该收到
{"type": "pong"}
```

### 2. 测试弹幕推送

观察控制台输出:
```
[WEBSOCKET] 用户 test 连接到房间 123 的直播采集
[LIVE_CAPTURE] 开始采集 douyin 房间 123
[WEBSOCKET] 推送数据：{"type": "live_data", "data": {...}}
```

### 3. 测试 AI 分析

查看网络请求:
```
POST /api/livestream/capture/analyze-comments
Status: 200 OK
Response: {"success": true, "data": {...}}
```

---

## 📝 注意事项

### 1. 性能优化
- **弹幕缓冲**: 不要每条都分析，积累 20-50 条再分析
- **防抖处理**: 避免频繁调用 API
- **限流**: 每分钟最多分析 10 次

### 2. 错误处理
- WebSocket 断线重连
- API 调用失败重试
- 降级到模拟数据

### 3. 权限问题
- 抖音开放平台需要审核
- 第三方服务注意稳定性
- 遵守平台规则

---

## 🎯 推荐方案

### 生产环境
✅ **抖音开放平台** (稳定可靠)

### 开发测试
✅ **第三方弹幕库** (快速上手)

### 演示展示
✅ **模拟数据** (无需配置)

---

## 📚 相关资源

- [抖音开放平台](https://open.douyin.com/)
- [DouyinLiveRecorder](https://github.com/ihmily/DouyinLiveRecorder)
- [websockets 文档](https://websockets.readthedocs.io/)
- [Vue WebSocket 使用](https://vuejs.org/guide/scaling-up/ssr.html)

---

## ✅ 快速开始 (5 分钟测试)

```bash
# 1. 安装第三方弹幕服务
git clone https://github.com/ihmily/DouyinLiveRecorder.git
cd DouyinLiveRecorder
pip install -r requirements.txt

# 2. 运行弹幕服务
python run_websocket_server.py --room_id 123456789

# 3. 前端连接
# 在 LiveStream.vue 中调用
connectRealTimeDanmu('123456789')

# 4. 查看效果
# 弹幕会自动积累并触发 AI 分析
```

---

**现在您已经有了完整的 WebSocket 弹幕接入方案！选择适合您的方案开始吧！** 🚀
