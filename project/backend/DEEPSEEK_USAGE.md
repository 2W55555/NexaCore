# DeepSeek 配置使用指南

## 📌 重要说明

**DeepSeek 是纯文本大模型，不支持语音识别（Whisper）功能。**

但您可以使用 DeepSeek 进行以下直播分析功能:

### ✅ DeepSeek 可以做的:

1. **直播话术分析** - 分析主播的转写文本
2. **弹幕/评论智能分析** - 分析观众弹幕，提取关键信息
3. **直播复盘报告生成** - 生成专业的分析报告
4. **情感分析** - 分析观众情感倾向
5. **关键词提取** - 提取观众关注焦点

### ❌ DeepSeek 不能做的:

1. **语音识别** - 无法将音频转换为文字
2. **实时语音转写** - 无法处理主播语音流

---

## 🎯 使用 DeepSeek 分析直播弹幕

### API 接口

```http
POST /api/livestream/capture/analyze-comments
Content-Type: application/json
Authorization: Bearer {your_token}

{
  "room_id": 123,
  "comments": [
    {"user": "用户 A", "content": "这个产品不错！", "type": "comment"},
    {"user": "用户 B", "content": "多少钱？", "type": "comment"}
  ],
  "viewer_count": 1500
}
```

### 返回结果

```json
{
  "success": true,
  "data": {
    "sentiment": {
      "positive": 70,
      "neutral": 25,
      "negative": 5
    },
    "focus_areas": [
      {"topic": "价格", "count": 15, "percentage": 30},
      {"topic": "质量", "count": 10, "percentage": 20}
    ],
    "purchase_intent": "高",
    "common_questions": ["多少钱？", "有优惠吗？"],
    "concerns": ["担心质量问题"],
    "suggestions": ["建议增加价格对比"],
    "hot_keywords": ["价格", "质量", "想要", "下单"]
  },
  "message": "分析成功"
}
```

---

## 💻 前端使用示例

### Vue 3 完整示例

```vue
<template>
  <div class="live-analysis">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>📊 直播弹幕智能分析</span>
          <el-button type="primary" @click="analyzeComments" :loading="analyzing">
            开始分析
          </el-button>
        </div>
      </template>
      
      <!-- 分析结果展示 -->
      <div v-if="analysisResult" class="analysis-result">
        <!-- 情感分析 -->
        <div class="result-section">
          <h3>😊 观众情感分析</h3>
          <el-progress :percentage="analysisResult.sentiment.positive" color="#67C23A" label="正面"/>
          <el-progress :percentage="analysisResult.sentiment.neutral" color="#909399" label="中性"/>
          <el-progress :percentage="analysisResult.sentiment.negative" color="#F56C6C" label="负面"/>
        </div>
        
        <!-- 关注焦点 -->
        <div class="result-section">
          <h3>🎯 观众关注焦点</h3>
          <el-tag 
            v-for="(area, index) in analysisResult.focus_areas" 
            :key="index"
            style="margin: 5px"
          >
            {{ area.topic }}: {{ area.percentage }}%
          </el-tag>
        </div>
        
        <!-- 购买意向 -->
        <div class="result-section">
          <h3>💰 购买意向</h3>
          <el-tag :type="getIntentType(analysisResult.purchase_intent)" size="large">
            {{ analysisResult.purchase_intent }}
          </el-tag>
        </div>
        
        <!-- 常见问题 -->
        <div class="result-section">
          <h3>❓ 常见问题</h3>
          <ul>
            <li v-for="(q, index) in analysisResult.common_questions" :key="index">
              {{ q }}
            </li>
          </ul>
        </div>
        
        <!-- 优化建议 -->
        <div class="result-section">
          <h3>💡 优化建议</h3>
          <el-alert
            v-for="(s, index) in analysisResult.suggestions"
            :key="index"
            :title="s"
            type="success"
            :closable="false"
            style="margin: 10px 0"
          />
        </div>
        
        <!-- 热词云 -->
        <div class="result-section">
          <h3>🔥 热词</h3>
          <div class="hot-words">
            <span 
              v-for="(word, index) in analysisResult.hot_keywords" 
              :key="index"
              class="hot-word"
              :style="{fontSize: getWordSize(index)}"
            >
              {{ word }}
            </span>
          </div>
        </div>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref } from 'vue';
import { ElMessage } from 'element-plus';

const roomId = ref(123);
const analyzing = ref(false);
const analysisResult = ref(null);

// 弹幕数据（从 WebSocket 获取）
const comments = ref([
  {"user": "用户 A", "content": "这个产品不错！", "type": "comment"},
  {"user": "用户 B", "content": "多少钱？", "type": "comment"},
  {"user": "用户 C", "content": "已下单", "type": "comment"},
  // ... 更多弹幕
]);

const viewerCount = ref(1500);

// 分析弹幕
async function analyzeComments() {
  analyzing.value = true;
  
  try {
    const response = await fetch('/api/livestream/capture/analyze-comments', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${localStorage.getItem('token')}`
      },
      body: JSON.stringify({
        room_id: roomId.value,
        comments: comments.value,
        viewer_count: viewerCount.value
      })
    });
    
    const result = await response.json();
    
    if (result.success) {
      analysisResult.value = result.data;
      ElMessage.success('分析完成！');
    } else {
      ElMessage.error('分析失败');
    }
  } catch (error) {
    ElMessage.error('分析失败：' + error.message);
  } finally {
    analyzing.value = false;
  }
}

// 获取意向标签类型
function getIntentType(intent) {
  const map = {
    '高': 'success',
    '中': 'warning',
    '低': 'danger'
  };
  return map[intent] || 'info';
}

// 获取热词大小
function getWordSize(index) {
  const sizes = ['24px', '20px', '18px', '16px', '14px', '12px'];
  return sizes[index] || '12px';
}
</script>

<style scoped>
.live-analysis {
  padding: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.analysis-result {
  margin-top: 20px;
}

.result-section {
  margin-bottom: 30px;
}

.result-section h3 {
  margin-bottom: 15px;
  color: #303133;
}

.hot-words {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
}

.hot-word {
  padding: 5px 10px;
  background: #f0f9ff;
  border-radius: 4px;
  color: #409EFF;
  font-weight: bold;
}
</style>
```

---

## 🔧 完整工作流程

```
1. 前端通过 WebSocket 接收弹幕
   ↓
2. 积累一定数量的弹幕（如 20-50 条）
   ↓
3. 调用 /capture/analyze-comments 接口
   ↓
4. DeepSeek 分析弹幕内容
   ↓
5. 返回分析结果（情感、焦点、意向等）
   ↓
6. 前端展示分析结果
```

---

## 📊 分析维度说明

### 1. 情感分析 (Sentiment Analysis)
- **positive**: 正面情感比例（如 70%）
- **neutral**: 中性情感比例（如 25%）
- **negative**: 负面情感比例（如 5%）

### 2. 关注焦点 (Focus Areas)
识别观众最关心的话题:
- 价格
- 质量
- 服务
- 物流
- 功能

### 3. 购买意向 (Purchase Intent)
- **高**: 大量"想要"、"已下单"、"多少钱"
- **中**: 有询问但犹豫
- **低**: 主要是围观

### 4. 常见问题 (Common Questions)
自动提取观众问得最多的问题

### 5. 用户担忧 (Concerns)
识别观众的疑虑和担心

### 6. 优化建议 (Suggestions)
基于分析结果给出改进建议

### 7. 热词 (Hot Keywords)
提取弹幕中出现频率最高的词汇

---

## ⚙️ 配置说明

### 1. 确保已配置 DeepSeek

在「系统设置」>「AI 配置」中添加:
```json
{
  "provider": "deepseek",
  "api_key": "your_deepseek_key",
  "base_url": "https://api.deepseek.com/v1",
  "model": "deepseek-chat"
}
```

### 2. 分析频率建议

- **实时分析**: 每 5-10 分钟分析一次
- **定时分析**: 每小时分析一次
- **触发分析**: 弹幕积累到一定数量时分析

### 3. 性能优化

```javascript
// 防抖处理
const analyzeWithDebounce = debounce(() => {
  analyzeComments();
}, 60000); // 1 分钟防抖

// 只分析最新 50 条弹幕
const recentComments = comments.value.slice(-50);
```

---

## 🎯 实际应用场景

### 场景 1: 实时优化话术
- 发现观众关心价格 → 主播立即讲解优惠政策
- 发现质量担忧 → 主播展示质量认证

### 场景 2: 自动触发营销
- 购买意向高时 → 立即发放优惠券
- 负面情感上升 → 客服介入解答

### 场景 3: 直播复盘
- 整场直播情感变化曲线
- 观众关注点变化趋势
- 转化关键时刻分析

---

## ❓ 常见问题

### Q1: DeepSeek 能直接识别主播语音吗？
**A**: 不能。DeepSeek 只能处理文本。如需识别主播语音，需要:
1. 使用专门的语音识别服务（如 OpenAI Whisper）
2. 将识别的文字交给 DeepSeek 分析

### Q2: 弹幕分析需要多少条数据？
**A**: 建议 20-50 条，太少不够准确，太多处理慢

### Q3: 分析一次需要多长时间？
**A**: 通常 3-10 秒，取决于弹幕数量

### Q4: 可以实时分析吗？
**A**: 可以，但建议设置防抖，避免频繁调用

---

## 📝 总结

**DeepSeek 的正确用法:**
- ✅ 分析弹幕文本 → 提取观众意图
- ✅ 分析直播话术 → 生成优化建议
- ✅ 生成复盘报告 → 专业分析文档

**如果需要语音识别:**
- ❌ DeepSeek 不支持
- ✅ 需要使用专门的 STT 服务（如 Whisper、讯飞等）

这样，您就可以充分利用已配置的 DeepSeek 来进行智能直播分析了！
