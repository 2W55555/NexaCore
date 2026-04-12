# 直播实时采集功能说明

## 已实现的功能

### 1. 实时采集服务 (`app/services/live_capture_service.py`)

#### LiveCaptureService 类
- **start_capture()**: 开始采集直播内容
  - 支持抖音、快手、视频号平台
  - 每 3 秒采集一次房间信息、观众数
  - 生成模拟弹幕数据（测试用）
  
- **stop_capture()**: 停止采集
- **_capture_douyin()**: 采集抖音直播数据
- **_save_to_database()**: 保存数据到数据库

#### SpeechRecognitionService 类
- **recognize_audio()**: 语音识别
  - 集成 OpenAI Whisper API
  - 支持音频文件识别

### 2. API 接口 (`app/routers/livestream.py`)

#### WebSocket 接口
```
WS /api/livestream/ws/live/{room_id}
```
- 实时推送直播采集数据
- 支持心跳检测 (ping/pong)
- 自动开始/停止采集

#### REST API
```
POST /api/livestream/capture/start
Body: {"room_id": 123}
Response: {"success": true, "message": "采集已启动"}

POST /api/livestream/capture/stop  
Body: {"room_id": 123}
Response: {"success": true, "message": "采集已停止"}

POST /api/livestream/capture/speech
Body: {"audio": "base64 编码的音频数据"}
Response: {"success": true, "text": "识别结果"}
```

## 技术架构

```
前端 (WebSocket) <--> 后端采集服务 <--> 直播平台 API
                                      |
                                      v
                                  数据库 (LiveMonitorRecord)
                                  
音频数据 --> Whisper API --> 文本识别
```

## 使用示例

### 前端 WebSocket 连接
```javascript
const ws = new WebSocket('ws://localhost:8000/api/livestream/ws/live/123');

ws.onopen = () => {
  console.log('连接到直播采集');
  // 发送心跳
  setInterval(() => ws.send('ping'), 30000);
};

ws.onmessage = (event) => {
  const data = JSON.parse(event.data);
  if (data.type === 'live_data') {
    console.log('观众数:', data.data.viewer_count);
    console.log('弹幕:', data.data.comments);
  }
};
```

### 调用 REST API
```javascript
// 开始采集
fetch('/api/livestream/capture/start', {
  method: 'POST',
  headers: {'Content-Type': 'application/json'},
  body: JSON.stringify({room_id: 123})
});

// 语音识别
fetch('/api/livestream/capture/speech', {
  method: 'POST',
  headers: {'Content-Type': 'application/json'},
  body: JSON.stringify({audio: audioBase64})
}).then(r => r.json()).then(data => {
  console.log('识别结果:', data.text);
});
```

## 当前限制

1. **弹幕数据**: 目前使用模拟数据，实际需要通过 WebSocket 连接直播平台获取真实弹幕
2. **语音识别**: 需要配置 OpenAI API Key
3. **平台限制**: 抖音、快手等平台的弹幕 API 未完全开放

## 后续优化方向

1. 接入抖音开放平台 WebSocket 获取真实弹幕
2. 使用 WebRTC 捕获主播音频进行实时识别
3. 增加弹幕情感分析、关键词提取
4. 支持更多直播平台

## 测试步骤

1. 确保后端服务运行
2. 在直播管理页面选择直播间
3. 点击"开始采集"按钮
4. 查看实时弹幕和数据更新
5. 测试语音识别功能
