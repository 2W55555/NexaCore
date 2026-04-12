<template>
  <div class="generate-page">
    <el-card shadow="hover" class="config-card">
      <template #header>
        <div class="card-header">
              <span>✨</span>
          <span>脚本生成器</span>
          <el-button text type="primary" size="small" @click="$router.push('/templates')">
            提示词工作台 →
          </el-button>
        </div>
      </template>

      <el-row :gutter="24">
        <!-- 左侧配置区 -->
        <el-col :span="10">
          <div class="config-section">
            <h4>① 选择车型</h4>
            <el-select
              v-model="form.model_id"
              placeholder="搜索并选择车型"
              filterable
              size="large"
              style="width: 100%"
              loading-text="加载中..."
            >
              <el-option-group v-for="brand in brandOptions" :key="brand.id" :label="brand.name">
                <el-option
                  v-for="model in brand.models"
                  :key="model.id"
                  :label="model.model_name"
                  :value="model.id"
                >
                  <div style="display: flex; justify-content: space-between;">
                    <span>{{ model.model_name }}</span>
                    <el-tag size="small" type="info">{{ model.price_min }}-{{ model.price_max }}万</el-tag>
                  </div>
                </el-option>
              </el-option-group>
            </el-select>
          </div>

          <div class="config-section">
            <h4>② 选择风格</h4>
            <el-radio-group v-model="form.style_type" size="large">
              <el-radio-button label="豪爽促销型">🔥 豪爽促销</el-radio-button>
              <el-radio-button label="专业避坑型">🛡️ 专业避坑</el-radio-button>
              <el-radio-button label="温馨家庭型">👨‍👩‍👧 温馨家庭</el-radio-button>
              <el-radio-button label="技术解析型">⚙️ 技术解析</el-radio-button>
            </el-radio-group>
          </div>

          <div class="config-section">
            <h4>③ 输入主题/灵感点</h4>
            <el-input
              v-model="form.topic"
              type="textarea"
              :rows="3"
              placeholder="例：M8大师版限时优惠活动、GS8空间实测、影豹动力体验..."
              maxlength="200"
              show-word-limit
            />
          </div>

          <div class="config-section">
            <h4>④ 选择提示词模板</h4>
            <el-select v-model="form.template_id" placeholder="使用默认模板" clearable size="large" style="width: 100%">
              <el-option
                v-for="tpl in templateList"
                :key="tpl.id"
                :label="`${tpl.name}${tpl.is_default ? ' (默认)' : ''}`"
                :value="tpl.id"
              >
                <div>
                  <strong>{{ tpl.name }}</strong>
                  <span style="color: #909399; font-size: 12px;"> - {{ tpl.description || '自定义提示词' }}</span>
                </div>
              </el-option>
            </el-select>
          </div>

          <div class="config-section">
            <h4>⑤ 生成选项</h4>
            <el-checkbox v-model="form.options.include_promotions">包含当前优惠信息</el-checkbox>
            <el-checkbox v-model="form.options.include_price">包含价格信息</el-checkbox>
            <div style="margin-top: 10px;">
              <span style="font-size: 13px; color: #606266; margin-right: 10px;">创意程度：</span>
              <el-slider v-model="creativityLevel" :min="0" :max="1" :step="0.1" :format-tooltip="(v: number) => `${(v * 100).toFixed(0)}%`" style="width: 200px; display: inline-block;" />
            </div>
          </div>

          <el-button
            type="primary"
            size="large"
            style="width: 100%; margin-top: 16px;"
            :loading="generating"
            :disabled="!form.model_id"
            @click="handleGenerate"
          >
            <span>✨</span>
            {{ generating ? 'AI 正在创作中...' : '🚀 开始生成' }}
          </el-button>
        </el-col>

        <!-- 右侧预览区 -->
        <el-col :span="14">
          <div class="preview-area">
            <div class="preview-header">
              <span>生成结果预览</span>
              <el-space v-if="generatedContent" :size="4" wrap>
                <el-button size="small" text type="primary" @click="handleCopy">复制内容</el-button>
                <el-button size="small" text type="success" @click="handleExport">导出Excel</el-button>
                <el-button size="small" @click="sendToFeishu" :loading="feishuLoading">🚀 飞书</el-button>
                <el-button size="small" text type="warning" @click="handleSaveFavorite">收藏</el-button>
                <el-tag v-if="similarityWarning" type="danger" size="small" effect="dark">
                  ⚠️ 相似度{{ similarityScore }}%
                </el-tag>
              </el-space>
            </div>

            <div class="preview-content" ref="previewRef">
              <el-empty v-if="!generating && !generatedContent" description="选择车型并点击「开始生成」">
                <template #image>
                  <span style="font-size: 80px;">✏️</span>
                </template>
                <p style="color: #909399; font-size: 14px;">AI将根据车型知识库和您选择的风格，自动创作口播脚本</p>
              </el-empty>

              <div v-if="generating && !generatedContent" class="generating-animation">
                <div class="typing-dots">
                  <span></span><span></span><span></span>
                </div>
                <p>AI正在分析车型信息、组织语言...</p>
              </div>

              <div v-if="generatedContent" class="result-content markdown-body" v-html="renderedMarkdown"></div>
            </div>
          </div>
        </el-col>
      </el-row>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted } from 'vue'
import api from '@/api'
import { ElMessage } from 'element-plus'
import MarkdownIt from 'markdown-it'

const md = new MarkdownIt({ html: true, breaks: true })

const _aiErrorMap: Record<string, string> = {
  'authentication': 'API Key 认证失败，请检查 AI 配置',
  'invalid api key': 'API Key 无效，请确认是否正确',
  'unauthorized': '认证未通过(401)，请检查 API Key',
  'forbidden': '访问被拒绝(403)，请确认账户权限',
  'rate limit': '请求频率超限，请稍后再试',
  'quota': 'API 配额/余额不足，请检查账户',
  'timeout': '连接超时，请检查网络或 API 地址',
  'connection': '网络连接失败，请检查 API 地址',
  'model not found': '模型不存在，请检查默认模型设置',
  'context length': '内容超长，请缩短输入文本',
  'governor': 'API 网关拒绝请求，请检查 API Key 和账户状态',
}
function _translateErr(msg: string): string {
  const l = msg.toLowerCase()
  for (const [k, v] of Object.entries(_aiErrorMap)) { if (l.includes(k)) return v }
  return msg
}

const form = reactive({
  model_id: null as number | null,
  style_type: '豪爽促销型',
  topic: '',
  template_id: null as number | null,
  variables: {} as Record<string, string>,
  options: {
    include_promotions: true,
    include_price: true,
    creativity_level: 0.7
  }
})

const creativityLevel = ref(0.7)
const generating = ref(false)
const generatedContent = ref('')
const generatedScriptId = ref<number | null>(null)
const feishuLoading = ref(false)
const similarityScore = ref(0)
const similarityWarning = ref(false)
const previewRef = ref<HTMLDivElement>()

const brandOptions = ref<any[]>([])
const templateList = ref<any[]>([])

const renderedMarkdown = computed(() => {
  if (!generatedContent.value) return ''
  return md.render(generatedContent.value)
})

onMounted(async () => {
  await Promise.all([fetchBrands(), fetchTemplates()])
})

async function fetchBrands() {
  try {
    const res = await api.get('/knowledge/brands')
    const brands = res.data
    for (const brand of brands) {
      const modelsRes = await api.get('/knowledge/models', { params: { brand_id: brand.id, page_size: 100 } })
      brand.models = modelsRes.data.items || []
    }
    brandOptions.value = brands.filter((b: any) => b.models && b.models.length > 0)
  } catch (e) {
    console.error(e)
  }
}

async function fetchTemplates() {
  try {
    const res = await api.get('/templates')
    templateList.value = res.data
  } catch (e) {
    console.error(e)
  }
}

async function handleGenerate() {
  if (!form.model_id) {
    ElMessage.warning('请先选择车型')
    return
  }

  generating.value = true
  generatedContent.value = ''
  similarityWarning.value = false
  similarityScore.value = 0

  try {
    const response = await fetch('/api/scripts/generate', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${localStorage.getItem('token')}`
      },
      body: JSON.stringify({
        ...form,
        options: { ...form.options, creativity_level: creativityLevel.value }
      })
    })

    const reader = response.body?.getReader()
    if (!reader) throw new Error('不支持流式响应')

    const decoder = new TextDecoder()
    let buffer = ''

    while (true) {
      const { done, value } = await reader.read()
      if (done) break

      buffer += decoder.decode(value, { stream: true })
      const lines = buffer.split('\n')
      buffer = lines.pop() || ''

      for (const line of lines) {
        if (!line.startsWith('data: ')) continue
        try {
          const jsonStr = line.slice(6).trim()
          if (!jsonStr) continue
          const data = JSON.parse(jsonStr)

          if (data.event === 'chunk') {
            generatedContent.value += data.data.content
            scrollToBottom()
          } else if (data.event === 'done') {
            generatedScriptId.value = data.data.script_id
            similarityScore.value = data.data.similarity_score * 100
            if (data.data.is_duplicate || data.data.similarity_score > 0.7) {
              similarityWarning.value = true
            }
            ElMessage.success(`脚本生成完成！耗时${(data.data.duration_ms / 1000).toFixed(1)}秒`)
          } else if (data.event === 'error') {
            ElMessage.error(_translateErr(data.data.message) || '生成失败')
          } else if (data.event === 'warning' && data.data.type === 'duplicate') {
            ElMessage.warning('检测到与已有脚本高度相似！')
          }
        } catch (e) {
          // ignore parse errors for partial chunks
        }
      }
    }
  } catch (e: any) {
    console.error(e)
    ElMessage.error(_translateErr(e.message) || '生成失败，请检查AI配置')
  } finally {
    generating.value = false
  }
}

function scrollToBottom() {
  setTimeout(() => {
    if (previewRef.value) {
      previewRef.value.scrollTop = previewRef.value.scrollHeight
    }
  }, 50)
}

function handleCopy() {
  navigator.clipboard.writeText(generatedContent.value).then(() => {
    ElMessage.success('已复制到剪贴板')
  }).catch(() => {
    const textarea = document.createElement('textarea')
    textarea.value = generatedContent.value
    document.body.appendChild(textarea)
    textarea.select()
    document.execCommand('copy')
    document.body.removeChild(textarea)
    ElMessage.success('已复制到剪贴板')
  })
}

async function handleExport() {
  if (!generatedScriptId.value) return
  try {
    const res = await api.post('/scripts/export', [generatedScriptId.value], {
      responseType: 'blob',
      headers: { 'Content-Type': 'application/json' }
    })
    const url = window.URL.createObjectURL(new Blob([res.data]))
    const link = document.createElement('a')
    link.href = url
    link.download = res.headers['content-disposition']?.split('filename=')[1] || `脚本_${Date.now()}.xlsx`
    link.click()
    window.URL.revokeObjectURL(url)
    ElMessage.success('导出成功')
  } catch (e) {
    ElMessage.error('导出失败')
  }
}

async function sendToFeishu() {
  if (!generatedScriptId.value) { ElMessage.warning('请先生成脚本'); return }
  feishuLoading.value = true
  try {
    const res = await api.post('/announcements/feishu/send', { task_type: 'script', source_id: generatedScriptId.value, chat_id: '' })
    ElMessage.success(res.data.message || '已发送至飞书')
  } catch (e: any) {
    const msg = e.response?.data?.detail || '发送失败'
    if (msg.includes('配置') || msg.includes('凭证')) {
      ElMessage.warning('请先在公告中心配置飞书应用凭证')
    } else {
      ElMessage.error(msg)
    }
  } finally {
    feishuLoading.value = false
  }
}

async function handleSaveFavorite() {
  if (!generatedScriptId.value) return
  try {
    await api.post(`/scripts/${generatedScriptId.value}/favorite`)
    ElMessage.success('已收藏')
  } catch (e) {
    ElMessage.error('操作失败')
  }
}
</script>

<style scoped>
.generate-page { max-width: 1400px; }
.card-header { display: flex; align-items: center; gap: 8px; font-size: 16px; font-weight: 600; }

.config-section { margin-bottom: 22px; }
.config-section h4 {
  font-size: 14px; color: #303133; margin-bottom: 10px;
  padding-left: 2px;
}
.config-section h4::before {
  content: ''; display: inline-block; width: 3px; height: 14px;
  background: #409EFF; border-radius: 2px; margin-right: 6px; vertical-align: middle;
}

.preview-area {
  border: 1px solid #e4e7ed; border-radius: 8px;
  background: #fafafa; display: flex; flex-direction: column;
  height: 680px;
}
.preview-header {
  display: flex; justify-content: space-between; align-items: center;
  padding: 12px 16px; border-bottom: 1px solid #e4e7ed;
  background: #fff; border-radius: 8px 8px 0 0;
  font-weight: 600; font-size: 14px;
}
.preview-content {
  flex: 1; overflow-y: auto; padding: 20px;
}
.result-content {
  background: #fff; padding: 24px; border-radius: 8px;
  box-shadow: 0 1px 4px rgba(0,0,0,0.04);
  line-height: 1.8;
}
.result-content :deep(table) {
  width: 100%; border-collapse: collapse; margin: 12px 0;
}
.result-content :deep(th), .result-content :deep(td) {
  border: 1px solid #dcdfe6; padding: 8px 12px; text-align: left;
  font-size: 14px;
}
.result-content :deep(th) { background: #f5f7fa; font-weight: 600; }

.generating-animation {
  display: flex; flex-direction: column; align-items: center;
  justify-content: center; height: 300px; gap: 20px;
}
.typing-dots { display: flex; gap: 8px; }
.typing-dots span {
  width: 12px; height: 12px; border-radius: 50%;
  background: #409EFF;
  animation: bounce 1.4s infinite ease-in-out both;
}
.typing-dots span:nth-child(1) { animation-delay: -0.32s; }
.typing-dots span:nth-child(2) { animation-delay: -0.16s; }

@keyframes bounce {
  0%, 80%, 100% { transform: scale(0); opacity: 0.5; }
  40% { transform: scale(1); opacity: 1; }
}
</style>
