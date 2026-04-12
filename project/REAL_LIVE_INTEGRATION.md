# 接入真实直播数据 - 完整方案

## 🎯 三种接入方案对比

### 方案 1: 抖音开放平台 (官方推荐) ⭐⭐⭐⭐⭐
**适用场景**: 生产环境、企业用户

**优点**:
- ✅ 官方 API，稳定可靠
- ✅ 数据完整 (弹幕、点赞、礼物、销售数据)
- ✅ 支持 WebSocket 实时推送
- ✅ 免费使用

**缺点**:
- ⏳ 需要申请审核 (3-7 天)
- 📋 需要营业执照

**接入步骤**:
1. 访问 https://open.douyin.com/
2. 注册开发者账号
3. 创建应用，获取 `app_key` 和 `app_secret`
4. 申请"直播间弹幕"权限
5. 配置回调地址
6. 等待审核通过

**所需材料**:
- 营业执照
- 开发者信息
- 应用信息

---

### 方案 2: 第三方弹幕库 (快速上手) ⭐⭐⭐⭐
**适用场景**: 开发测试、个人使用

**优点**:
- ✅ 无需申请，立即可用
- ✅ 免费开源
- ✅ 支持多个平台

**缺点**:
- ⚠️ 依赖第三方维护
- ⚠️ 可能有稳定性问题

**推荐项目**:

#### 2.1 DouyinLiveRecorder
- GitHub: https://github.com/ihmily/DouyinLiveRecorder
- 支持：抖音、快手、视频号
- 功能：直播录制 + 弹幕获取

**安装使用**:
```bash
# 1. 克隆项目
git clone https://github.com/ihmily/DouyinLiveRecorder.git
cd DouyinLiveRecorder

# 2. 安装依赖
pip install -r requirements.txt

# 3. 运行弹幕服务
python run_websocket_server.py --room_id 123456789

# 4. 前端连接
ws = new WebSocket('ws://localhost:8888/danmu')
```

#### 2.2 go-cqhttp + 抖音插件
- GitHub: https://github.com/Mrs4s/go-cqhttp
- 支持：多平台
- 功能：弹幕推送

---

### 方案 3: 手动配置直播间 (最简单) ⭐⭐⭐
**适用场景**: 演示、测试

**优点**:
- ✅ 无需任何配置
- ✅ 立即使用
- ✅ 适合演示

**缺点**:
- ⚠️ 数据需要手动输入
- ⚠️ 无实时弹幕

**使用方式**:
1. 在直播监控页面点击"➕ 添加直播间"
2. 填写直播间信息
3. 使用模拟数据进行弹幕分析

---

## 🚀 推荐方案：方案 2 (第三方弹幕库)

### 快速开始 (5 分钟)

#### 步骤 1: 安装弹幕服务

```bash
# 1. 克隆项目
cd e:\ai\project
git clone https://github.com/ihmily/DouyinLiveRecorder.git

# 2. 进入目录
cd DouyinLiveRecorder

# 3. 安装依赖
pip install -r requirements.txt
```

#### 步骤 2: 运行弹幕服务

```bash
# 方式 1: 直接运行 (指定房间 ID)
python run_websocket_server.py --room_id 123456789

# 方式 2: 配置文件
# 编辑 config.json
{
  "websocket_port": 8888,
  "rooms": [
    {"platform": "douyin", "room_id": "123456789"},
    {"platform": "kuaishou", "room_id": "987654321"}
  ]
}

# 运行
python run_websocket_server.py
```

#### 步骤 3: 修改前端连接

在 `frontend/src/views/LiveStream.vue` 中添加:

```typescript
// 连接第三方弹幕服务
function connectRealTimeDanmu(roomId: string) {
  ws.value = new WebSocket('ws://localhost:8888/danmu')
  
  ws.value.onopen = () => {
    console.log('✅ 弹幕服务已连接')
    
    // 订阅房间
    ws.value?.send(JSON.stringify({
      action: 'subscribe',
      room_id: roomId,
      platform: 'douyin'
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
      
      commentBuffer.value.push(comment)
      
      // 积累到 20 条时分析
      if (commentBuffer.value.length >= 20) {
        analyzeComments(commentBuffer.value.slice(-50))
        commentBuffer.value = []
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
```

#### 步骤 4: 测试

1. 打开浏览器访问：http://localhost:5174/
2. 进入直播管理 > 直播监控
3. 添加直播间 (输入真实房间 ID)
4. 点击"弹幕智能分析"
5. 选择直播间，点击"开始分析"

---

## 📊 完整数据流

```
抖音直播间
    ↓ (HTTP 轮询或 WebSocket)
DouyinLiveRecorder
    ↓ (WebSocket: ws://localhost:8888/danmu)
前端 Vue 组件
    ↓ (积累 20-50 条弹幕)
调用 DeepSeek API
    ↓ (POST /api/livestream/capture/analyze-comments)
AI 分析结果
    ↓
前端展示可视化
```

---

## 🔧 后端配置

### 环境变量 (.env)

```bash
# 弹幕服务配置
DANMU_WS_URL=ws://localhost:8888/danmu

# 分析配置
COMMENT_ANALYSIS_THRESHOLD=20  # 积累多少条弹幕开始分析
COMMENT_ANALYSIS_MAX=50        # 最多分析多少条
ANALYSIS_INTERVAL=300          # 分析间隔 (秒)

# DeepSeek 配置
DEEPSEEK_API_KEY=your_api_key
DEEPSEEK_BASE_URL=https://api.deepseek.com/v1
DEEPSEEK_MODEL=deepseek-chat
```

---

## 📝 注意事项

### 1. 性能优化
- **弹幕缓冲**: 积累 20-50 条再分析，避免频繁调用
- **防抖处理**: 设置分析间隔，建议 5-10 分钟一次
- **限流**: 每分钟最多分析 10 次

### 2. 错误处理
- WebSocket 断线重连
- API 调用失败重试
- 降级到模拟数据

### 3. 法律合规
- 遵守平台规则
- 不要用于商业用途 (除非获得官方授权)
- 尊重用户隐私

---

## 🎯 最佳实践

### 开发环境
```bash
# 使用第三方弹幕库
python run_websocket_server.py --room_id 123456789
```

### 生产环境
```bash
# 申请抖音开放平台
# 配置官方 WebSocket
DOUYIN_APP_KEY=your_app_key
DOUYIN_APP_SECRET=your_app_secret
```

### 演示环境
```bash
# 使用模拟数据
# 无需配置
```

---

## ✅ 快速验证

### 测试弹幕服务是否正常

```bash
# 1. 运行弹幕服务
python run_websocket_server.py --room_id 123456789

# 2. 使用 wscat 测试 WebSocket
wscat -c ws://localhost:8888/danmu

# 3. 发送订阅消息
{"action": "subscribe", "room_id": "123456789"}

# 4. 应该收到弹幕数据
{"type": "danmaku", "nickname": "用户 A", "content": "666"}
```

### 测试 AI 分析

```bash
# 使用 curl 测试后端 API
curl -X POST http://localhost:8000/api/livestream/capture/analyze-comments \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -d '{
    "room_id": 1,
    "comments": [
      {"user": "用户 A", "content": "这个产品不错！"},
      {"user": "用户 B", "content": "多少钱？"}
    ],
    "viewer_count": 1500
  }'
```

---

## 📚 相关资源

- [抖音开放平台](https://open.douyin.com/)
- [DouyinLiveRecorder](https://github.com/ihmily/DouyinLiveRecorder)
- [go-cqhttp](https://github.com/Mrs4s/go-cqhttp)
- [DeepSeek API 文档](https://platform.deepseek.com/api-docs/)

---

## 🚀 立即开始

**推荐路线**:
1. ✅ 先使用 **方案 2** (第三方弹幕库) 快速验证功能
2. ✅ 如果需要生产使用，申请 **方案 1** (官方 API)
3. ✅ 演示展示使用 **方案 3** (手动配置)

**现在就开始吧！选择适合您的方案接入真实直播！** 🎉
