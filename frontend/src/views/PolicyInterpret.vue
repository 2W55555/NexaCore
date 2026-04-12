<template>
  <div class="policy-page page-wrapper">
    <el-row :gutter="16">
      <!-- 左侧：上传+配置 -->
      <el-col :span="9">
        <el-card shadow="hover" class="upload-card">
          <template #header>
            <div class="card-header"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="vertical-align:-2px;margin-right:4px"><path d="M14 2H6C4.9 2 4 2.9 4 4V20C4 21.1 4.9 22 6 22H18C19.1 22 20 21.1 20 20V8L14 2Z"/><polyline points="14 2 14 8 20 8"/></svg><span>政策文档解读</span></div>
          </template>

          <!-- 文件上传区 -->
          <div class="upload-section">
            <h4>① 上传政策文档</h4>
            <el-upload
              ref="uploadRef"
              drag
              :auto-upload="false"
              :limit="1"
              :on-change="handleFileChange"
              :on-remove="handleFileRemove"
              accept=".txt,.pdf,.docx,.doc"
            >
              <div class="upload-dragger-inner">
                <svg width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="#c0c8d4" stroke-width="1.2" stroke-linecap="round" stroke-linejoin="round"><path d="M14 2H6C4.9 2 4 2.9 4 4V20C4 21.1 4.9 22 6 22H18C19.1 22 20 21.1 20 20V8L14 2Z"/><polyline points="14 2 14 8 20 8"/></svg>
                <p style="margin-top: 12px; color: #606266;">将文件拖到此处，或<span style="color: #409EFF; cursor: pointer;">点击上传</span></p>
                <p style="font-size: 12px; color: #909399; margin-top: 6px;">支持 TXT / PDF / DOCX / DOC 格式</p>
              </div>
            </el-upload>
            <div v-if="uploadedFile" class="file-info">
              <el-tag type="success" size="small">✅ {{ uploadedFile.name }}</el-tag>
              <span style="font-size: 12px; color: #909399; margin-left: 8px;">{{ formatSize(uploadedFile.size) }}</span>
            </div>
          </div>

          <!-- 模板选择 -->
          <div class="config-section">
            <h4>② 选择分析模板</h4>
            <el-select v-model="form.template_id" placeholder="使用默认模板" clearable size="default" style="width: 100%">
              <el-option
                v-for="tpl in templateList"
                :key="tpl.id"
                :label="`${tpl.name}${tpl.is_default ? ' (默认)' : ''}`"
                :value="tpl.id"
              >
                <div>
                  <strong>{{ tpl.name }}</strong>
                  <span style="color: #909399; font-size: 12px; margin-left: 6px;">{{ tpl.description || '' }}</span>
                </div>
              </el-option>
            </el-select>
          </div>

          <!-- 自定义提示词 -->
          <div class="config-section">
            <h4>③ 自定义分析提示词（可选）</h4>
            <el-input
              v-model="form.customAnalysisPrompt"
              type="textarea"
              :rows="3"
              placeholder="自定义分析提示词，留空则使用模板默认提示词..."
              maxlength="1000"
              show-word-limit
            />
            <el-input
              v-model="form.customPlanPrompt"
              type="textarea"
              :rows="2"
              placeholder="自定义计划生成提示词，留空则使用模板默认提示词..."
              maxlength="500"
              show-word-limit
              style="margin-top: 10px;"
            />
          </div>

          <!-- 操作按钮 -->
          <el-button
            type="primary"
            size="large"
            style="width: 100%; margin-top: 16px;"
            :loading="analyzing || uploading"
            :disabled="!uploadedFile && !currentInterpId"
            @click="startAnalyze"
          >
            开始 AI 分析
            {{ analyzing ? 'AI 正在分析中...' : '' }}
          </el-button>
        </el-card>

        <!-- 模板管理 -->
        <el-card shadow="hover" style="margin-top: 16px;">
          <template #header>
            <div class="card-header"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="vertical-align:-2px;margin-right:4px"><path d="M12 20H21"/><path d="M16.5 3.5C17.33 2.67 18.67 2.67 19.5 3.5C20.33 4.33 20.33 5.67 19.5 6.5L7 19L3 20L4 16L16.5 3.5Z"/></svg><span>分析模板管理</span></div>
          </template>
          <div style="display: flex; justify-content: flex-end; margin-bottom: 12px;">
            <el-button size="small" type="primary" @click="showTemplateDialog('create')">+ 新建模板</el-button>
          </div>
          <div v-if="templateList.length === 0" style="text-align: center; padding: 20px; color: #909399;">
            暂无自定义模板，点击上方按钮创建
          </div>
          <div v-for="tpl in templateList" :key="tpl.id" class="template-item" :class="{ 'is-default': tpl.is_default }">
            <div class="tpl-info">
              <strong>{{ tpl.name }}</strong>
              <el-tag v-if="tpl.is_default" size="small" type="success">默认</el-tag>
              <el-tag v-if="tpl.is_system" size="small" type="info">系统</el-tag>
              <p style="font-size: 12px; color: #909399; margin-top: 4px;">{{ tpl.description || '无描述' }}</p>
            </div>
            <div class="tpl-actions">
              <el-button v-if="!tpl.is_system && !tpl.is_default" size="small" text type="primary" @click="setAsDefault(tpl.id)">设为默认</el-button>
              <el-button v-if="!tpl.is_system" size="small" text type="primary" @click="showTemplateDialog('edit', tpl)">编辑</el-button>
              <el-button v-if="!tpl.is_system" size="small" text type="danger" @click="deleteTemplate(tpl.id)">删除</el-button>
            </div>
          </div>
        </el-card>
      </el-col>

      <!-- 右侧：结果展示 + 历史 -->
      <el-col :span="15">
        <el-card shadow="hover" class="result-card">
          <template #header>
            <div class="result-header">
              <span><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="vertical-align:-2px;margin-right:4px"><line x1="18" y1="20" x2="18" y2="10"/><line x1="12" y1="20" x2="12" y2="4"/><line x1="6" y1="20" x2="6" y2="14"/></svg><span>分析结果</span></span>
              <el-space v-if="hasResult">
                <el-button size="small" text type="primary" @click="copyResult">复制全部</el-button>
                <el-button size="small" text type="success" @click="exportPDF" :loading="exporting">导出 PDF</el-button>
                <el-button size="small" text type="warning" @click="toggleFavorite" :class="{ 'is-fav': currentInterp && currentInterp.is_favorited }">
                {{ currentInterp && currentInterp.is_favorited ? '★ 已收藏' : '☆ 收藏' }}
              </el-button>
                <el-button size="small" text @click="sendToFeishu('policy')" :loading="feishuSending">
                  下发至飞书
                </el-button>
              </el-space>
            </div>
          </template>

          <div class="result-content" ref="resultRef">
            <el-empty v-if="!analyzing && !hasResult" description="上传政策文档并点击「开始 AI 分析」">
              <template #image><svg width="64" height="64" viewBox="0 0 24 24" fill="none" stroke="#c0c8d4" stroke-width="1" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/></svg></template>
              <p style="color: #909399; font-size: 14px;">AI 将对政策文档进行深度分析，输出摘要、结论和行动计划</p>
            </el-empty>

            <div v-if="analyzing" class="analyzing-status">
              <div class="phase-indicator">
                <div class="phase" :class="{ active: currentPhase >= 1, done: currentPhase > 1 }">
                  <span class="phase-dot"></span>
                  <span>摘要分析</span>
                </div>
                <div class="phase-line" :class="{ active: currentPhase > 1 }"></div>
                <div class="phase" :class="{ active: currentPhase >= 2, done: currentPhase > 2 }">
                  <span class="phase-dot"></span>
                  <span>核心结论</span>
                </div>
                <div class="phase-line" :class="{ active: currentPhase > 2 }"></div>
                <div class="phase" :class="{ active: currentPhase >= 3 }">
                  <span class="phase-dot"></span>
                  <span>行动计划</span>
                </div>
              </div>
              <div class="typing-dots"><span></span><span></span><span></span></div>
            </div>

            <div v-if="hasResult" class="result-sections">
              <div v-if="resultSummary" class="section-block">
                <div class="section-title"><svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="vertical-align:-2px;margin-right:4px"><path d="M12 20H21"/><path d="M16.5 3.5C17.33 2.67 18.67 2.67 19.5 3.5C20.33 4.33 20.33 5.67 19.5 6.5L7 19L3 20L4 16L16.5 3.5Z"/></svg> 政策摘要</div>
                <div class="section-body markdown-body" v-html="renderMD(resultSummary)"></div>
              </div>
              <div v-if="resultConclusion" class="section-block">
                <div class="section-title"><svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="vertical-align:-2px;margin-right:4px"><path d="M9.09 9C9.33 8.33 9.81 7.77 10.44 7.44C11.07 7.11 11.8 7.03 12.48 7.21C13.16 7.39 13.74 7.82 14.12 8.41C14.5 9 14.64 9.71 14.52 10.4C14.4 11.09 14.03 11.71 13.5 12.15C12.96 12.59 12.28 12.82 11.58 12.8C10.89 12.78 10.22 12.51 9.71 12.04"/><line x1="12" y1="17" x2="12.01" y2="17"/></svg> 核心结论</div>
                <div class="section-body markdown-body" v-html="renderMD(resultConclusion)"></div>
              </div>
              <div v-if="resultPlan" class="section-block">
                <div class="section-title"><svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="vertical-align:-2px;margin-right:4px"><rect x="3" y="4" width="18" height="18" rx="2" ry="2"/><line x1="16" y1="2" x2="16" y2="6"/><line x1="8" y1="2" x2="8" y2="6"/><line x1="3" y1="10" x2="21" y2="10"/></svg> 本月行动方案</div>
                <div class="section-body markdown-body" v-html="renderMD(resultPlan)"></div>
              </div>
            </div>
          </div>
        </el-card>

        <!-- 历史记录 -->
        <el-card shadow="hover" style="margin-top: 16px;">
          <template #header>
            <div class="card-header"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="vertical-align:-2px;margin-right:4px"><circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/></svg><span>历史解读记录</span></div>
          </template>
          <el-input
            v-model="searchKeyword"
            placeholder="搜索标题..."
            clearable
            size="small"
            prefix-icon="Search"
            style="margin-bottom: 12px;"
            @input="debounceFetchHistory"
          />
          <div v-if="historyList.length === 0" style="text-align: center; padding: 20px; color: #909399;">
            暂无解读记录
          </div>
          <div v-for="item in historyList" :key="item.id" class="history-item" @click="loadHistory(item)">
            <div class="history-info">
              <strong>{{ item.title }}</strong>
              <div style="display: flex; gap: 8px; margin-top: 6px;">
                <el-tag size="small" :type="item.status === 1 ? 'success' : 'info'">{{ item.status === 1 ? '已完成' : '待分析' }}</el-tag>
                <el-tag v-if="item.is_favorited" size="small" type="warning">★ 收藏</el-tag>
                <span style="font-size: 12px; color: #909399;">{{ formatDate(item.created_at) }}</span>
              </div>
            </div>
            <div class="history-actions">
              <el-button size="small" text type="danger" @click.stop="deleteInterpretation(item.id)">删除</el-button>
            </div>
          </div>
          <div v-if="historyTotal > pageSize" style="text-align: center; margin-top: 12px;">
            <el-pagination
              small
              layout="prev, pager, next"
              :total="historyTotal"
              :page-size="pageSize"
              :current-page="currentPage"
              @current-change="fetchHistory"
            />
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 模板编辑对话框 -->
    <el-dialog v-model="templateDialogVisible" :title="templateEditMode === 'create' ? '新建分析模板' : '编辑分析模板'" width="680px" destroy-on-close>
      <el-form :model="templateForm" label-width="100px" label-position="top">
        <el-form-item label="模板名称" required>
          <el-input v-model="templateForm.name" placeholder="例：汽车补贴政策专项分析" maxlength="50" show-word-limit />
        </el-form-item>
        <el-form-item label="描述">
          <el-input v-model="templateForm.description" placeholder="简要说明此模板的用途" maxlength="200" show-word-limit />
        </el-form-item>
        <el-form-item label="系统角色提示词" required>
          <el-input v-model="templateForm.system_prompt" type="textarea" :rows="3" placeholder="定义 AI 的角色和专业背景..." maxlength="500" show-word-limit />
        </el-form-item>
        <el-form-item label="分析提示词">
          <el-input v-model="templateForm.analysis_prompt" type="textarea" :rows="4" placeholder="指导 AI 如何分析政策文档的提示词..." maxlength="2000" show-word-limit />
        </el-form-item>
        <el-form-item label="计划生成提示词">
          <el-input v-model="templateForm.plan_prompt" type="textarea" :rows="3" placeholder="指导 AI 如何生成月度行动计划的提示词..." maxlength="1000" show-word-limit />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="templateDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="saveTemplate" :loading="savingTemplate">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted } from 'vue'
import api from '@/api'
import { ElMessage, ElMessageBox } from 'element-plus'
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

const uploadRef = ref()
const resultRef = ref<HTMLDivElement>()
const uploadedFile = ref<File | null>(null)
const currentInterpId = ref<number | null>(null)
const currentInterp = ref<any>(null)
const analyzing = ref(false)
const uploading = ref(false)
const exporting = ref(false)
const feishuSending = ref(false)
const currentPhase = ref(0)

const resultSummary = ref('')
const resultConclusion = ref('')
const resultPlan = ref('')

const form = reactive({
  template_id: null as number | null,
  customAnalysisPrompt: '',
  customPlanPrompt: ''
})

const templateList = ref<any[]>([])
const templateDialogVisible = ref(false)
const templateEditMode = ref<'create' | 'edit'>('create')
const savingTemplate = ref(false)
const templateForm = reactive({
  id: null as number | null,
  name: '',
  description: '',
  system_prompt: '',
  analysis_prompt: '',
  plan_prompt: ''
})

const historyList = ref<any[]>([])
const historyTotal = ref(0)
const currentPage = ref(1)
const pageSize = 10
const searchKeyword = ref('')

const hasResult = computed(() => resultSummary.value || resultConclusion.value || resultPlan.value)

onMounted(async () => {
  await fetchTemplates()
  await fetchHistory()
})

function renderMD(text: string): string {
  if (!text) return ''
  return md.render(text)
}

function formatSize(bytes: number): string {
  if (bytes < 1024) return bytes + ' B'
  if (bytes < 1048576) return (bytes / 1024).toFixed(1) + ' KB'
  return (bytes / 1048576).toFixed(1) + ' MB'
}

function formatDate(dateStr: string): string {
  const d = new Date(dateStr)
  const m = String(d.getMonth() + 1).padStart(2, '0')
  const day = String(d.getDate()).padStart(2, '0')
  const h = String(d.getHours()).padStart(2, '0')
  const min = String(d.getMinutes()).padStart(2, '0')
  return `${m}-${day} ${h}:${min}`
}

async function fetchTemplates() {
  try {
    const res = await api.get('/policy/templates')
    templateList.value = res.data
  } catch (e) {
    console.error(e)
  }
}

async function fetchHistory() {
  try {
    const params: any = { page: currentPage.value, page_size: pageSize }
    if (searchKeyword.value) params.keyword = searchKeyword.value
    const res = await api.get('/policy/interpretations', { params })
    historyList.value = res.data.items
    historyTotal.value = res.data.total
  } catch (e) {
    console.error(e)
  }
}
let searchTimer: any = null
function debounceFetchHistory() {
  clearTimeout(searchTimer)
  searchTimer = setTimeout(() => { currentPage.value = 1; fetchHistory() }, 400)
}

function handleFileChange(file: any) {
  uploadedFile.value = file.raw
  currentInterpId.value = null
  currentInterp.value = null
  resetResults()
}

function handleFileRemove() {
  uploadedFile.value = null
  currentInterpId.value = null
  resetResults()
}

function resetResults() {
  resultSummary.value = ''
  resultConclusion.value = ''
  resultPlan.value = ''
  currentPhase.value = 0
}

async function startAnalyze() {
  let interpId = currentInterpId.value

  if (!interpId && uploadedFile.value) {
    uploading.value = true
    try {
      const formData = new FormData()
      formData.append('file', uploadedFile.value)
      const res = await api.post('/policy/upload', formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      })
      interpId = res.data.id
      currentInterpId.value = interpId
      ElMessage.success(`文档「${res.data.title}」上传成功`)
    } catch (e: any) {
      const response = e.response
      const data = response && response.data ? response.data : null
      const detail = data && data.detail ? data.detail : null
      ElMessage.error(detail || '上传失败')
      return
    } finally {
      uploading.value = false
    }
  }

  if (!interpId) {
    ElMessage.warning('请先上传文档或选择历史记录')
    return
  }

  analyzing.value = true
  currentPhase.value = 1
  resetResults()

  try {
    const body: any = {}
    if (form.template_id) body.template_id = form.template_id
    const customs: any = {}
    if (form.customAnalysisPrompt.trim()) customs.analysis = form.customAnalysisPrompt.trim()
    if (form.customPlanPrompt.trim()) customs.plan = form.customPlanPrompt.trim()
    if (Object.keys(customs).length > 0) body.custom_prompts = customs

    const response = await fetch('/api/policy/analyze/' + interpId, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${localStorage.getItem('token')}`
      },
      body: JSON.stringify(body)
    })

    if (!response.ok) {
      let errMsg = `请求失败 (${response.status})`
      try { const errData = await response.json(); errMsg = errData.detail || errMsg } catch (_) {}
      throw new Error(errMsg)
    }

    const reader = response.body && response.body.getReader ? response.body.getReader() : null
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

          if (data.type === 'analysis' && data.content !== undefined) {
            resultSummary.value += data.content
            scrollToBottom()
          } else if (data.type === 'conclusion' && data.content !== undefined) {
            if (currentPhase.value < 2) currentPhase.value = 2
            resultConclusion.value += data.content
            scrollToBottom()
          } else if (data.type === 'plan' && data.content !== undefined) {
            if (currentPhase.value < 3) currentPhase.value = 3
            resultPlan.value += data.content
            scrollToBottom()
          } else if (data.type === 'error') {
            ElMessage.error(_translateErr(data.message) || 'AI分析过程中出现错误')
          } else if (data.type === 'done') {
            ElMessage.success('分析完成！')
            await fetchHistory()
            await loadCurrentInterp(interpId)
          } else if (data.type === 'failed') {
            ElMessage.warning('分析部分完成，部分内容可能为空')
            await fetchHistory()
            await loadCurrentInterp(interpId)
          }
        } catch (e) {
          // ignore partial parse errors
        }
      }
    }
  } catch (e: any) {
    console.error(e)
    ElMessage.error(_translateErr(e.message) || '分析失败，请检查AI配置')
  } finally {
    analyzing.value = false
  }
}

async function loadCurrentInterp(id: number) {
  try {
    const res = await api.get('/policy/interpretations/' + id)
    currentInterp.value = res.data
  } catch (e) { /* ignore */ }
}

function scrollToBottom() {
  setTimeout(() => {
    if (resultRef.value) resultRef.value.scrollTop = resultRef.value.scrollHeight
  }, 50)
}

function copyResult() {
  const text = [
    resultSummary.value ? '## 政策摘要\n' + resultSummary.value : '',
    resultConclusion.value ? '## 核心结论\n' + resultConclusion.value : '',
    resultPlan.value ? '## 本月行动方案\n' + resultPlan.value : ''
  ].filter(Boolean).join('\n\n')

  navigator.clipboard.writeText(text).then(() => {
    ElMessage.success('已复制到剪贴板')
  }).catch(() => {
    const ta = document.createElement('textarea')
    ta.value = text
    document.body.appendChild(ta)
    ta.select()
    document.execCommand('copy')
    document.body.removeChild(ta)
    ElMessage.success('已复制到剪贴板')
  })
}

async function exportPDF() {
  if (!currentInterpId.value) return
  exporting.value = true
  try {
    const res = await api.post('/policy/export/' + currentInterpId.value, null, {
      responseType: 'blob',
      headers: { 'Content-Type': 'application/json' }
    })
    const url = window.URL.createObjectURL(new Blob([res.data]))
    const link = document.createElement('a')
    link.href = url
    const cd = res.headers['content-disposition'] || ''
    const fnameMatch = cd.match(/filename\*?=(?:UTF-8''|"?)([^";]+)/)
    const filename = fnameMatch && fnameMatch[1] ? decodeURIComponent(fnameMatch[1]) : `政策解读_${Date.now()}.pdf`
    link.download = filename
    link.click()
    window.URL.revokeObjectURL(url)
    ElMessage.success('PDF 导出成功')
  } catch (e) {
    ElMessage.error('导出失败')
  } finally {
    exporting.value = false
  }
}

async function toggleFavorite() {
  if (!currentInterpId.value) return
  try {
    const res = await api.post('/policy/' + currentInterpId.value + '/favorite')
    if (currentInterp.value) currentInterp.value.is_favorited = res.data.is_favorited
    ElMessage.success(res.data.is_favorited ? '已收藏' : '已取消收藏')
  } catch (e) {
    ElMessage.error('操作失败')
  }
}

async function sendToFeishu(type: string) {
  if (!currentInterpId.value) { ElMessage.warning('请先选择记录'); return }
  feishuSending.value = true
  try {
    const res = await api.post('/announcements/feishu/send', {
      task_type: type,
      source_id: currentInterpId.value,
      chat_id: ''
    })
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
    feishuSending.value = false
  }
}

async function loadHistory(item: any) {
  currentInterpId.value = item.id
  currentInterp.value = item
  resultSummary.value = item.summary || ''
  resultConclusion.value = item.conclusion || ''
  resultPlan.value = item.monthly_plan || ''
  scrollToBottom()
}

async function deleteInterpretation(id: number) {
  try {
    await ElMessageBox.confirm('确定要删除这条解读记录吗？', '确认删除', { type: 'warning' })
    await api.delete('/policy/interpretations/' + id)
    ElMessage.success('已删除')
    if (currentInterpId.value === id) {
      currentInterpId.value = null
      currentInterp.value = null
      resetResults()
    }
    await fetchHistory()
  } catch (e: any) {
    if (e !== 'cancel') ElMessage.error('删除失败')
  }
}

// ---- Template Management ----
function showTemplateDialog(mode: 'create' | 'edit', tpl?: any) {
  templateEditMode.value = mode
  if (mode === 'edit' && tpl) {
    templateForm.id = tpl.id
    templateForm.name = tpl.name
    templateForm.description = tpl.description || ''
    templateForm.system_prompt = tpl.system_prompt || ''
    templateForm.analysis_prompt = tpl.analysis_prompt || ''
    templateForm.plan_prompt = tpl.plan_prompt || ''
  } else {
    templateForm.id = null
    templateForm.name = ''
    templateForm.description = ''
    templateForm.system_prompt = ''
    templateForm.analysis_prompt = ''
    templateForm.plan_prompt = ''
  }
  templateDialogVisible.value = true
}

async function saveTemplate() {
  if (!templateForm.name.trim() || !templateForm.system_prompt.trim()) {
    ElMessage.warning('请填写模板名称和系统角色提示词')
    return
  }
  savingTemplate.value = true
  try {
    const payload: any = {
      name: templateForm.name.trim(),
      description: templateForm.description.trim(),
      system_prompt: templateForm.system_prompt.trim(),
      analysis_prompt: templateForm.analysis_prompt.trim(),
      plan_prompt: templateForm.plan_prompt.trim(),
      variables: []
    }
    if (templateEditMode.value === 'create') {
      await api.post('/policy/templates', payload)
      ElMessage.success('模板创建成功')
    } else {
      await api.put('/policy/templates/' + templateForm.id, payload)
      ElMessage.success('模板更新成功')
    }
    templateDialogVisible.value = false
    await fetchTemplates()
  } catch (e) {
    ElMessage.error('保存失败')
  } finally {
    savingTemplate.value = false
  }
}

async function setAsDefault(id: number) {
  try {
    await api.post('/policy/templates/' + id + '/set-default')
    ElMessage.success('已设为默认')
    await fetchTemplates()
  } catch (e) {
    ElMessage.error('操作失败')
  }
}

async function deleteTemplate(id: number) {
  try {
    await ElMessageBox.confirm('确定要删除该模板吗？', '确认删除', { type: 'warning' })
    await api.delete('/policy/templates/' + id)
    ElMessage.success('已删除')
    await fetchTemplates()
  } catch (e: any) {
    if (e !== 'cancel') ElMessage.error('删除失败')
  }
}
</script>

<style scoped>
.policy-page { }

.card-header { display: flex; align-items: center; gap: 8px; font-size: 15px; font-weight: 700; }
.result-header { display: flex; justify-content: space-between; align-items: center; }
.result-header span { display: flex; align-items: center; gap: 6px; font-size: 15px; font-weight: 700; }

.upload-section h4, .config-section h4 {
  font-size: 13px; color: var(--text-primary); margin-bottom: 10px; font-weight: 700;
  padding-left: 2px;
}
.upload-section h4::before, .config-section h4::before {
  content: ''; display: inline-block; width: 3px; height: 13px;
  background: var(--primary); border-radius: 2px; margin-right: 6px; vertical-align: middle;
}

.file-info { margin-top: 10px; display: flex; align-items: center; }

.result-content {
  min-height: 420px; max-height: 560px; overflow-y: auto;
}
.analyzing-status { display: flex; flex-direction: column; align-items: center; padding: 30px 0; gap: 20px; }

.phase-indicator { display: flex; align-items: center; gap: 0; width: 360px; }
.phase { display: flex; flex-direction: column; align-items: center; gap: 6px; opacity: 0.35; transition: all 0.3s; }
.phase.active { opacity: 1; }
.phase.done { opacity: 0.7; }
.phase-dot { width: 24px; height: 24px; border-radius: 50%; background: #dcdfe6; transition: all 0.3s; }
.phase.active .phase-dot { background: #409EFF; box-shadow: 0 0 8px rgba(64,158,255,0.4); }
.phase.done .phase-dot { background: #67c23a; }
.phase span:last-child { font-size: 11px; white-space: nowrap; }
.phase-line { width: 50px; height: 2px; background: #dcdfe6; transition: all 0.3s; }
.phase-line.active { background: #67c23a; }

.typing-dots { display: flex; gap: 8px; }
.typing-dots span {
  width: 10px; height: 10px; border-radius: 50%;
  background: #409EFF;
  animation: bounce 1.4s infinite ease-in-out both;
}
.typing-dots span:nth-child(1) { animation-delay: -0.32s; }
.typing-dots span:nth-child(2) { animation-delay: -0.16s; }

@keyframes bounce {
  0%, 80%, 100% { transform: scale(0); opacity: 0.5; }
  40% { transform: scale(1); opacity: 1; }
}

.result-sections { padding: 4px 0; }
.section-block { margin-bottom: 18px; }
.section-title {
  display: flex; align-items: center; gap: 6px;
  font-size: 14px; font-weight: 700; color: var(--text-primary);
  padding: 8px 12px; background: rgba(240,247,255,0.5); border-radius: 6px; margin-bottom: 8px;
  border-left: 3px solid var(--primary);
}
.section-body {
  background: linear-gradient(135deg, #ffffff 0%, #fafcff 100%); padding: 16px 18px; border-radius: 8px;
  border: 1px solid rgba(22,119,255,0.08); box-shadow: 0 1px 3px rgba(0,82,217,0.04);
  line-height: 1.75; font-size: 14px;
}
.section-body :deep(table) { width: 100%; border-collapse: collapse; margin: 10px 0; }
.section-body :deep(th), .section-body :deep(td) { border: 1px solid #e4e7ed; padding: 7px 10px; text-align: left; font-size: 13px; }
.section-body :deep(th) { background: #f5f7fa; font-weight: 600; }

.template-item {
  display: flex; justify-content: space-between; align-items: center;
  padding: 10px 12px; border: 1px solid rgba(22,119,255,0.12); border-radius: 8px;
  margin-bottom: 8px; background: linear-gradient(135deg, #ffffff 0%, #fafcff 100%); transition: all 0.25s ease;
}
.template-item:hover { border-color: rgba(22,119,255,0.2); box-shadow: 0 4px 16px rgba(0,82,217,0.08); }
.template-item.is-default { border-color: #b3e19d; background: linear-gradient(135deg,#f0f9eb 0%,#fff 50%); }
.tpl-info strong { font-size: 13px; color: var(--text-primary); }
.tpl-info p { margin: 0; }
.tpl-actions { display: flex; gap: 4px; flex-shrink: 0; }

.history-item {
  display: flex; justify-content: space-between; align-items: center;
  padding: 10px 12px; border-bottom: 1px solid rgba(22,119,255,0.06); cursor: pointer;
  transition: background 0.2s;
}
.history-item:hover { background: rgba(240,247,255,0.5); }
.history-info { flex: 1; }
.history-info strong { font-size: 13px; color: var(--text-primary); }
.history-actions { flex-shrink: 0; }

.is-fav { color: #e6a23c !important; }
</style>
