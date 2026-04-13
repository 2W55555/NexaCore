<template>
  <div class="generate-page page-wrapper">
    <div class="main-layout">
      <!-- 左侧配置区 -->
      <div class="config-panel">
          <div class="config-header">
            <div class="config-title">
              <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 2L15.09 8.26L22 9.27L17 14.14L18.18 21.02L12 17.77L5.82 21.02L7 14.14L2 9.27L8.91 8.26L12 2Z"/></svg>
              <span>脚本生成器</span>
            </div>
            <el-button text type="primary" size="small" @click="$router.push('/templates')">
              提示词工作台 →
            </el-button>
          </div>

          <div class="config-body">
            <div class="config-step">
              <div class="step-title">
                <span class="step-number">01</span>
                <span class="step-label">选择车型</span>
              </div>
              <el-select
                v-model="form.model_id"
                placeholder="搜索并选择车型"
                filterable
                size="large"
                class="full-width"
                loading-text="加载中..."
                :loading="loadingModels"
              >
                <el-option-group v-for="brand in brandOptions" :key="brand.id" :label="brand.name">
                  <el-option
                    v-for="model in brand.models || []"
                    :key="model.id"
                    :label="model.series_name ? `${model.series_name} ${model.model_name}` : model.model_name"
                    :value="model.id"
                  >
                    <div class="model-option">
                      <span>{{ model.series_name ? `${model.series_name} ${model.model_name}` : model.model_name }}</span>
                      <el-tag size="small" type="info">{{ (model.price_min / 10000).toFixed(1) }}-{{ (model.price_max / 10000).toFixed(1) }}万</el-tag>
                    </div>
                  </el-option>
                </el-option-group>
              </el-select>
            </div>

            <div class="config-step">
              <div class="step-title">
                <span class="step-number">02</span>
                <span class="step-label">选择风格</span>
              </div>
              <div class="style-selector">
                <el-radio-group v-model="form.style_type" class="style-group">
                  <el-radio-button label="豪爽促销型">豪爽促销</el-radio-button>
                  <el-radio-button label="专业避坑型">专业避坑</el-radio-button>
                  <el-radio-button label="温馨家庭型">温馨家庭</el-radio-button>
                  <el-radio-button label="技术解析型">技术解析</el-radio-button>
                </el-radio-group>
              </div>
            </div>

            <div class="config-step">
              <div class="step-title">
                <span class="step-number">03</span>
                <span class="step-label">输入主题/灵感点</span>
              </div>
              <el-input
                v-model="form.topic"
                type="textarea"
                :rows="3"
                placeholder="例：M8 大师版限时优惠活动、GS8 空间实测、影豹动力体验..."
                maxlength="200"
                show-word-limit
                class="full-width"
              />
            </div>

            <div class="config-step">
              <div class="step-title">
                <span class="step-number">04</span>
                <span class="step-label">选择提示词模板</span>
              </div>
              <el-select v-model="form.template_id" placeholder="使用默认模板" clearable size="large" class="full-width">
                <el-option
                  v-for="tpl in templateList"
                  :key="tpl.id"
                  :label="`${tpl.name}${tpl.is_default ? ' (默认)' : ''}`"
                  :value="tpl.id"
                >
                  <div class="template-option">
                    <strong>{{ tpl.name }}</strong>
                    <span class="desc">{{ tpl.description || '自定义提示词' }}</span>
                  </div>
                </el-option>
              </el-select>
            </div>

            <div class="config-step">
              <div class="step-title">
                <span class="step-number">05</span>
                <span class="step-label">生成选项</span>
              </div>
              <div class="generate-options">
                <el-checkbox v-model="form.options.include_promotions" class="option-item">包含当前优惠信息</el-checkbox>
                <el-checkbox v-model="form.options.include_price" class="option-item">包含价格信息</el-checkbox>
                <div class="creativity-control">
                  <span class="control-label">创意程度</span>
                  <el-slider v-model="creativityLevel" :min="0" :max="1" :step="0.1" :format-tooltip="(v: number) => `${(v * 100).toFixed(0)}%`" class="creativity-slider" />
                </div>
              </div>
            </div>

            <el-button
              type="primary"
              size="large"
              class="generate-btn"
              :loading="generating"
              :disabled="!form.model_id"
              @click="handleGenerate"
            >
              <svg v-if="!generating" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" style="margin-right: 6px;"><path d="M12 2L15.09 8.26L22 9.27L17 14.14L18.18 21.02L12 17.77L5.82 21.02L7 14.14L2 9.27L8.91 8.26L12 2Z"/></svg>
              {{ generating ? 'AI 正在创作中...' : '开始生成' }}
            </el-button>
          </div>
        </div>

      <!-- 右侧预览区 -->
      <div class="preview-panel">
          <div class="preview-header">
            <span class="preview-title">生成结果预览</span>
            <el-space v-if="generatedContent" :size="4" wrap>
              <el-button size="small" text type="primary" @click="handleCopy">复制</el-button>
              <el-button size="small" text type="success" @click="handleExport">导出</el-button>
              <el-button size="small" @click="sendToFeishu" :loading="feishuLoading">飞书</el-button>
              <el-button size="small" text type="warning" @click="handleSaveFavorite">收藏</el-button>
              <el-tag v-if="similarityWarning" type="danger" size="small" effect="dark">
                ⚠️ 相似度{{ similarityScore }}%
              </el-tag>
            </el-space>
          </div>

          <div class="preview-content" ref="previewRef">
            <el-empty v-if="!generating && !generatedContent" description="选择车型并点击「开始生成」">
              <template #image>
                <div class="empty-icon">
                  <svg width="80" height="80" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">
                    <path d="M12 19l7-7 3 3-7 7-3-3z" fill="#409EFF" stroke="none"/>
                    <path d="M18 13l-1.5-7.5L2 2l3.5 14.5L13 18l5-5z" fill="none"/>
                    <path d="M2 2l7.586 7.586" stroke="#909399"/>
                    <circle cx="11" cy="11" r="2" fill="#409EFF" stroke="none"/>
                  </svg>
                </div>
              </template>
              <p class="empty-hint">AI 将根据车型知识库和您选择的风格，自动创作口播脚本</p>
            </el-empty>

            <div v-if="generating && !generatedContent" class="generating-animation">
              <div class="typing-dots">
                <span></span><span></span><span></span>
              </div>
              <p>AI 正在分析车型信息、组织语言...</p>
            </div>

            <div v-if="generatedContent" class="result-content markdown-body" v-html="renderedMarkdown"></div>
          </div>
        </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import MarkdownIt from 'markdown-it'
import api from '@/api'
import { useUserStore } from '@/stores/user'

const md = new MarkdownIt()

const userStore = useUserStore()

interface Model {
  id: number
  series_name: string
  model_name: string
  price_min: number
  price_max: number
}

interface Brand {
  id: number
  name: string
  models: Model[]
}

interface Template {
  id: number
  name: string
  description: string
  is_default: boolean
}

const loadingModels = ref(false)
const brandOptions = ref<any[]>([])
const templateList = ref<Template[]>([])
const generating = ref(false)
const generatedContent = ref('')
const generatedScriptId = ref<number | null>(null)
const feishuLoading = ref(false)
const similarityWarning = ref(false)
const similarityScore = ref(0)
const creativityLevel = ref(0.5)
const previewRef = ref<HTMLElement | null>(null)

const form = reactive({
  model_id: null as number | null,
  style_type: '豪爽促销型',
  topic: '',
  template_id: null as number | null,
  options: {
    include_promotions: false,
    include_price: false
  }
})

const renderedMarkdown = computed(() => {
  if (!generatedContent.value) return ''
  return md.render(generatedContent.value)
})

onMounted(async () => {
  await Promise.all([fetchBrands(), fetchTemplates()])
})

async function fetchBrands() {
  loadingModels.value = true
  try {
    // 先获取所有品牌
    const res = await api.get('/knowledge/brands')
    const brands = res.data.data || res.data
    const brandList = Array.isArray(brands) ? brands : []
    
    // 为每个品牌加载车型
    const brandsWithModels = await Promise.all(
      brandList.map(async (brand: any) => {
        try {
          const modelRes = await api.get('/knowledge/models', {
            params: { brand_id: brand.id, page: 1, page_size: 100 }
          })
          const modelData = modelRes.data.data || modelRes.data
          const models = modelData.items || modelData.list || []
          return { ...brand, models }
        } catch (e) {
          console.error(`加载${brand.name}的车型失败:`, e)
          return { ...brand, models: [] }
        }
      })
    )
    
    brandOptions.value = brandsWithModels.filter((b: any) => b.models && b.models.length > 0)
  } catch (e: any) {
    console.error('获取品牌失败:', e)
    ElMessage.error(e.response?.data?.detail || '获取品牌失败')
  } finally {
    loadingModels.value = false
  }
}

async function fetchTemplates() {
  try {
    const res = await api.get('/templates')
    const data = res.data && res.data.data ? res.data.data : null
    templateList.value = (data && data.items) ? data.items : []
    const defaultTpl = templateList.value.find((t: Template) => t.is_default)
    if (defaultTpl && !form.template_id) {
      form.template_id = defaultTpl.id
    }
  } catch (e) {
    console.error('获取模板失败:', e)
  }
}

async function handleGenerate() {
  if (!form.model_id) {
    ElMessage.warning('请选择车型')
    return
  }
  generating.value = true
  generatedContent.value = ''
  generatedScriptId.value = null
  similarityWarning.value = false
  
  try {
    const res = await api.post('/scripts/generate_stream', {
      model_id: form.model_id,
      style_type: form.style_type,
      topic: form.topic,
      template_id: form.template_id || undefined,
      options: form.options,
      creativity_level: creativityLevel.value
    }, {
      responseType: 'stream'
    })
    
    const reader = res.data.getReader()
    const decoder = new TextDecoder()
    let buffer = ''
    
    while (true) {
      const { done, value } = await reader.read()
      if (done) break
      
      buffer += decoder.decode(value, { stream: true })
      const lines = buffer.split('\n')
      buffer = lines.pop() || ''
      
      for (const line of lines) {
        if (line.startsWith('data: ')) {
          try {
            const data = JSON.parse(line.slice(6))
            if (data.event === 'chunk') {
              generatedContent.value += data.data.content
              scrollToBottom()
            } else if (data.event === 'complete') {
              generatedScriptId.value = data.data.script_id
              if (data.data.similarity_score) {
                similarityScore.value = data.data.similarity_score
                if (similarityScore.value > 70) {
                  similarityWarning.value = true
                }
              }
              ElMessage.success(`脚本生成完成！耗时${(data.data.duration_ms / 1000).toFixed(1)}秒`)
            } else if (data.event === 'error') {
              ElMessage.error(_translateErr(data.data.message) || '生成失败')
            } else if (data.event === 'warning' && data.data.type === 'duplicate') {
              ElMessage.warning('检测到与已有脚本高度相似！')
            }
          } catch (e) {
            // ignore parse errors
          }
        }
      }
    }
  } catch (e: any) {
    console.error(e)
    ElMessage.error(_translateErr(e.message) || '生成失败，请检查 AI 配置')
  } finally {
    generating.value = false
  }
}

function _translateErr(msg: string): string {
  if (!msg) return ''
  if (msg.includes('API_KEY') || msg.includes('api_key')) return 'AI 配置错误：缺少 API Key'
  if (msg.includes('timeout')) return '请求超时'
  if (msg.includes('network')) return '网络错误'
  return msg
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
    const disposition = res.headers['content-disposition']
    const filename = disposition && disposition.split('filename=')[1] ? disposition.split('filename=')[1] : `脚本_${Date.now()}.xlsx`
    link.download = filename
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
    const response = e.response
    const data = response && response.data ? response.data : null
    const detail = data && data.detail ? data.detail : null
    const msg = detail || '发送失败'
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
.generate-page {
  overflow: hidden;
}

.main-layout {
  display: flex;
  gap: 20px;
  align-items: stretch;
}

/* ===== 左侧配置面板 ===== */
.config-panel {
  background: linear-gradient(135deg, #ffffff 0%, #fafcff 100%);
  border-radius: 16px;
  border: 1px solid rgba(22, 119, 255, 0.12);
  box-shadow: 0 4px 16px rgba(0, 82, 217, 0.08);
  overflow: hidden;
  display: flex;
  flex-direction: column;
  width: 45%;
  min-width: 380px;
  max-width: 520px;
}

.config-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 18px 22px;
  border-bottom: 1px solid rgba(22, 119, 255, 0.08);
  background: #fff;
  flex-shrink: 0;
}

.config-title {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 17px;
  font-weight: 700;
  color: var(--text-primary);
}

.config-body {
  padding: 22px;
}

.config-step {
  margin-bottom: 24px;
}

.step-title {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 12px;
  font-size: 14px;
  font-weight: 700;
  color: var(--text-primary);
}

.step-number {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-width: 28px;
  height: 28px;
  padding: 0 8px;
  background: linear-gradient(135deg, #409EFF 0%, #2c8bf5 100%);
  color: #fff;
  border-radius: 6px;
  font-size: 13px;
  font-weight: 700;
}

.step-label {
  font-weight: 700;
}

.full-width {
  width: 100%;
}

.model-option {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.template-option {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.template-option .desc {
  font-size: 12px;
  color: var(--text-secondary);
}

.style-selector {
  margin-top: 8px;
}

.style-group {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  width: 100%;
}

.style-group :deep(.el-radio-button) {
  flex: 1;
  min-width: 80px;
}

.style-group :deep(.el-radio-button__inner) {
  width: 100%;
  text-align: center;
  border-radius: 8px;
  padding: 10px 12px;
  font-weight: 600;
  transition: all 0.25s ease;
}

.generate-options {
  display: flex;
  flex-direction: column;
  gap: 10px;
  margin-top: 8px;
}

.option-item {
  font-size: 13px;
  color: var(--text-regular);
}

.creativity-control {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-top: 4px;
  padding: 10px 12px;
  background: rgba(240, 247, 255, 0.4);
  border-radius: 8px;
  border: 1px solid rgba(22, 119, 255, 0.06);
}

.control-label {
  font-size: 13px;
  color: var(--text-regular);
  font-weight: 600;
  white-space: nowrap;
}

.creativity-slider {
  flex: 1;
}

.generate-btn {
  width: 100%;
  height: 46px;
  font-size: 15px;
  font-weight: 700;
  border-radius: 10px;
  margin-top: 8px;
  background: linear-gradient(135deg, #409EFF 0%, #2c8bf5 100%);
  box-shadow: 0 4px 12px rgba(64, 158, 255, 0.3);
  transition: all 0.25s ease;
}

.generate-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 6px 20px rgba(64, 158, 255, 0.4);
}

/* ===== 右侧预览面板 ===== */
.preview-panel {
  background: linear-gradient(135deg, #ffffff 0%, #fafcff 100%);
  border-radius: 16px;
  border: 1px solid rgba(22, 119, 255, 0.12);
  box-shadow: 0 4px 16px rgba(0, 82, 217, 0.08);
  overflow: hidden;
  display: flex;
  flex-direction: column;
  flex: 1;
}

.preview-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 18px 22px;
  border-bottom: 1px solid rgba(22, 119, 255, 0.08);
  background: #fff;
  flex-shrink: 0;
}

.preview-title {
  font-size: 16px;
  font-weight: 700;
  color: var(--text-primary);
}

.preview-content {
  padding: 22px;
  background: rgba(240, 247, 255, 0.3);
}

.empty-icon {
  display: flex;
  align-items: center;
  justify-content: center;
  margin-bottom: 16px;
}

.empty-hint {
  color: var(--text-secondary);
  font-size: 13px;
  line-height: 1.6;
}

.generating-animation {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 300px;
  gap: 20px;
}

.typing-dots {
  display: flex;
  gap: 8px;
}

.typing-dots span {
  width: 12px;
  height: 12px;
  border-radius: 50%;
  background: #409EFF;
  animation: bounce 1.4s infinite ease-in-out both;
}

.typing-dots span:nth-child(1) { animation-delay: -0.32s; }
.typing-dots span:nth-child(2) { animation-delay: -0.16s; }

@keyframes bounce {
  0%, 80%, 100% { transform: scale(0); opacity: 0.5; }
  40% { transform: scale(1); opacity: 1; }
}

.result-content {
  background: #fff;
  padding: 24px;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0, 82, 217, 0.06);
  line-height: 1.8;
  color: var(--text-secondary);
}

.result-content :deep(table) {
  width: 100%;
  border-collapse: collapse;
  margin: 12px 0;
}

.result-content :deep(th),
.result-content :deep(td) {
  border: 1px solid #e4e7ed;
  padding: 8px 12px;
  text-align: left;
  font-size: 14px;
}

.result-content :deep(th) {
  background: #f5f7fa;
  font-weight: 600;
}
</style>
