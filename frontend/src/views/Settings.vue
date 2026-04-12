<template>
  <div class="settings-page page-wrapper">
    <el-row :gutter="20">
      <el-col :span="14">
        <!-- AI 接入配置 -->
        <el-card shadow="hover">
          <template #header><span><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="vertical-align:-2px;margin-right:4px"><path d="M10 13a5 5 0 0 0 7.54.54l3-3a5 5 0 0 0-7.07-7.07l-1.72 1.71"/><path d="M14 11a5 5 0 0 0-7.54-.54l-3 3a5 5 0 0 0 7.07 7.07l1.71-1.71"/></svg>AI 接入配置</span></template>

          <div v-if="aiProviders.length > 1" class="current-provider-bar">
            <span class="cp-label">当前使用：</span>
            <el-select v-model="activeProviderIndex" size="small" style="width: 220px;" @change="(val: number) => setActive(val)">
              <el-option v-for="(p, idx) in aiProviders" :key="idx" :label="p.display_name || p.provider || ('服务商 ' + (idx + 1))" :value="idx">
                <div style="display:flex;align-items:center;gap:6px;">
                  <span class="cp-dot" :class="{ 'is-active': idx === activeProviderIndex }"></span>
                  <span>{{ p.display_name || p.provider }}</span>
                  <el-tag size="small" :type="idx === activeProviderIndex ? 'success' : 'info'" effect="light">{{ p.default_model || '未选模型' }}</el-tag>
                </div>
              </el-option>
            </el-select>
          </div>

          <div class="providers-scroll-wrap">
          <div v-for="(provider, index) in aiProviders" :key="index" class="provider-card" :class="{ 'is-active': index === activeProviderIndex }">
            <div class="provider-header">
              <h4><span v-if="index === activeProviderIndex" class="active-badge" style="color:#67C23A;font-weight:600">当前使用</span>{{ provider.display_name || provider.provider }}</h4>
              <div class="provider-header-actions">
                <el-button v-if="index !== activeProviderIndex && aiProviders.length > 1" type="success" link size="small" @click="setActive(index)">设为当前使用</el-button>
                <el-button text type="danger" size="small" @click="removeProvider(index)" v-if="aiProviders.length > 1">删除</el-button>
              </div>
            </div>
            <el-form :model="provider" label-width="100px" size="default">
              <el-form-item label="服务商名称"><el-input v-model="provider.provider" placeholder="如: openai, deepseek, qwen" /></el-form-item>
              <el-form-item label="显示名称"><el-input v-model="provider.display_name" placeholder="如: OpenAI GPT-4, DeepSeek" /></el-form-item>
              <el-form-item label="API地址"><el-input v-model="provider.base_url" placeholder="https://api.openai.com/v1" /></el-form-item>
              <el-form-item label="API Key">
                <el-tooltip :disabled="!provider._showKey || !provider.api_key" :content="provider.api_key" placement="top" effect="dark" :show-after="200">
                  <el-input v-model="provider.api_key" :type="provider._showKey ? 'text' : 'password'" placeholder="sk-..." style="font-family: Consolas, 'Courier New', monospace;" @click="provider._showKey && copyKey(provider.api_key)">
                    <template #prefix><el-icon><Key /></el-icon></template>
                    <template #suffix><span class="key-toggle" @click.stop="provider._showKey = !provider._showKey" :title="provider._showKey ? '隐藏' : '显示'">{{ provider._showKey ? '隐藏' : '显示' }}</span></template>
                  </el-input>
                </el-tooltip>
                <div v-if="provider._showKey && provider.api_key" class="key-full-text"><span class="key-copy-hint">点击上方内容可复制 · </span><a @click="copyKey(provider.api_key)">一键复制</a></div>
              </el-form-item>
              <el-form-item label="可用模型">
                <el-select v-model="provider.models" multiple filterable allow-create default-first-option style="width: 100%" placeholder="输入模型名后回车添加">
                  <el-option v-for="model in commonModels" :key="model.value" :label="model.label" :value="model.value" />
                </el-select>
              </el-form-item>
              <el-form-item label="默认模型">
                <el-select v-model="provider.default_model" style="width: 100%">
                  <el-option v-for="m in provider.models" :key="m" :label="m" :value="m" />
                </el-select>
              </el-form-item>
            </el-form>
          </div>
          </div>

          <el-button @click="addProvider" style="margin-top: 16px; width: 100%; border-style: dashed;">+ 添加更多AI服务商</el-button>

          <div style="margin-top: 24px; display: flex; gap: 12px;">
            <el-button type="primary" @click="saveConfig" :loading="saving">保存配置</el-button>
            <el-button @click="testConnection" :loading="testing">测试连通性</el-button>
          </div>
        </el-card>

        <!-- 飞书集成配置 -->
        <el-card shadow="hover" style="margin-top: 20px;">
          <template #header>
            <div style="display: flex; justify-content: space-between; align-items: center;">
              <span>飞书集成配置</span>
              <el-tag :type="feishuConfig.has_config ? 'success' : 'info'" size="small">
                {{ feishuConfig.has_config ? '已配置' : '未配置' }}
              </el-tag>
            </div>
          </template>
          <el-form :model="feishuForm" label-width="100px" :disabled="feishuSaving">
            <el-form-item label="App ID">
              <el-input v-model="feishuForm.app_id" placeholder="飞书应用 App ID" />
            </el-form-item>
            <el-form-item label="App Secret">
              <el-input v-model="feishuForm.app_secret" placeholder="飞书应用 App Secret" show-password type="password" />
            </el-form-item>
            <el-form-item label="群聊ID列表">
              <div style="display: flex; gap: 8px; flex-wrap: wrap;">
                <el-input v-for="(chat, idx) in feishuForm.chat_ids" :key="idx" v-model="feishuForm.chat_ids[idx]" placeholder="群聊 chat_id" style="width: 200px;" />
                <el-button type="primary" link size="small" @click="addChatId" style="margin-top: 4px;">+</el-button>
              </div>
            </el-form-item>
            <el-form-item>
              <el-button type="primary" :loading="feishuSaving" @click="saveFeishuConfig">保存配置</el-button>
              <el-button :loading="feishuTesting" @click="testFeishuConnection">测试连接</el-button>
              <span v-if="feishuSaved" class="save-hint">已保存</span>
            </el-form-item>
          </el-form>
          <div class="feishu-tips">
            <p><b>配置步骤：</b></p>
            <p>1. 访问<a href="https://open.feishu.cn" target="_blank">飞书开放平台</a> → 创建企业自建应用</p>
            <p>2. 在「凭证与基础信息」页面获取 App ID 和 App Secret</p>
            <p>3. 开通「机器人」能力，并添加权限：<code>im:message:send_as_bot</code></p>
            <p>4. 将应用发布并添加到目标群聊（群设置 → 群机器人 → 添加机器人）</p>
            <p>5. 获取群聊ID：在群设置中找到「群号」或通过API获取</p>
            <p style="color: #E6A23C; margin-top: 8px;"><b>提示：</b>每个用户可以独立配置自己的飞书应用，互不影响</p>
          </div>
        </el-card>
      </el-col>

      <el-col :span="10">
        <el-card shadow="hover" class="right-help-card">
          <template #header><span>使用说明</span></template>
          <div class="help-section">
            <h4>支持的AI服务商</h4>
            <el-table :data="supportedProviders" size="small" stripe>
              <el-table-column prop="name" label="服务商" />
              <el-table-column prop="base_url" label="API地址" show-overflow-tooltip />
              <el-table-column prop="models" label="推荐模型" show-overflow-tooltip />
            </el-table>
          </div>
          <div class="help-section" style="margin-top: 20px;">
            <h4>⚙️ 配置步骤</h4>
            <el-steps direction="vertical" :active="3" finish-status="success">
              <el-step title="获取API Key" description="在AI服务商官网注册并创建API Key" />
              <el-step title="填写配置信息" description="在左侧填写API地址、Key、选择模型" />
              <el-step title="测试并保存" description="点击「测试连通性」确认无误后保存" />
            </el-steps>
          </div>
          <div class="help-section" style="margin-top: 20px;">
            <h4>常见问题</h4>
            <el-collapse accordion>
              <el-collapse-item title="如何获取OpenAI API Key？">访问 https://platform.openai.com/api-keys 创建新的API Key。注意：国内可能需要代理。</el-collapse-item>
              <el-collapse-item title="推荐使用哪个国产大模型？">推荐 DeepSeek（性价比高）或 通义千问（阿里云稳定）。两者都兼容OpenAI接口格式。</el-collapse-item>
              <el-collapse-item title="可以同时配置多个AI吗？">可以！系统会使用第一个（优先级最高）的配置进行调用。</el-collapse-item>
            </el-collapse>
          </div>
        </el-card>

        <!-- 飞书配置历史记录 - 右下角 -->
        <el-card shadow="hover" style="margin-top: 16px;" class="feishu-history-right-card">
          <template #header>
            <span>飞书配置历史</span>
          </template>
          <div class="history-scroll-wrap">
            <el-table :data="feishuHistory" size="small" stripe v-if="feishuHistory.length > 0">
              <el-table-column label="App ID" prop="app_id" min-width="150" show-overflow-tooltip>
                <template #default="{ row }"><code>{{ row.app_id }}</code></template>
              </el-table-column>
              <el-table-column label="Secret" width="70">
                <template #default="{ row }">{{ row.app_secret ? '•••' : '-' }}</template>
              </el-table-column>
              <el-table-column label="群聊" min-width="140">
                <template #default="{ row }">
                  <div v-if="row.chat_ids && row.chat_ids.length">
                    <el-tag v-for="(cid, ci) in row.chat_ids" :key="ci" size="small" style="margin: 1px 2px;">{{ cid }}</el-tag>
                  </div>
                  <span v-else>-</span>
                </template>
              </el-table-column>
              <el-table-column label="时间" width="140">
                <template #default="{ row }">{{ formatTime(row.updated_at) }}</template>
              </el-table-column>
              <el-table-column label="操作" width="60" fixed="right">
                <template #default="{ row }">
                  <el-popconfirm title="确定删除？" @confirm="deleteFeishuConfig(row)">
                    <template #reference><el-button link type="danger" size="small">删</el-button></template>
                  </el-popconfirm>
                </template>
              </el-table-column>
            </el-table>
            <div v-else-if="feishuHistoryLoaded && !feishuHistory.length" class="empty-text" style="padding: 12px 0; text-align: center;">暂无配置记录</div>
          </div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted } from 'vue'
import api from '@/api'
import { ElMessage } from 'element-plus'
import { Key } from '@element-plus/icons-vue'
import { useUserStore } from '@/stores/user'

const userStore = useUserStore()
const isAdmin = computed(() => userStore.userInfo && userStore.userInfo.role === 'admin')

const saving = ref(false)
const testing = ref(false)
const activeProviderIndex = ref(0)

const aiProviders = reactive<any[]>([{ provider: '', display_name: '', base_url: '', api_key: '', models: [], default_model: '' }])

const commonModels = [
  { value: 'gpt-4o', label: 'GPT-4o' }, { value: 'gpt-4o-mini', label: 'GPT-4o Mini' }, { value: 'gpt-4-turbo', label: 'GPT-4 Turbo' },
  { value: 'gpt-4.1', label: 'GPT-4.1' }, { value: 'o3', label: 'OpenAI o3' }, { value: 'o4-mini', label: 'OpenAI o4-mini' },
  { value: 'deepseek-chat', label: 'DeepSeek V3' }, { value: 'deepseek-v3.2', label: 'DeepSeek V3.2' }, { value: 'deepseek-reasoner', label: 'DeepSeek R1 (推理)' },
  { value: 'deepseek-coder', label: 'DeepSeek Coder' }, { value: 'qwen-max', label: '通义千问 Max (Qwen3)' }, { value: 'qwen3.5-plus', label: '通义千问 3.5 Plus' },
  { value: 'qwen3.5-omni', label: '通义千问 3.5 Omni (多模态)' }, { value: 'qwen3.6-plus', label: '通义千问 3.6 Plus' }, { value: 'qwen-plus', label: '通义千问 Plus' },
  { value: 'qwen-turbo', label: '通义千问 Turbo' }, { value: 'qwen-vl-max', label: '通义千问 VL-Max (视觉)' }, { value: 'wanx2.7-image', label: 'Wan2.7 Image (图像生成)' },
  { value: 'glm-5', label: 'GLM-5' }, { value: 'glm-4-plus', label: 'GLM-4 Plus' }, { value: 'glm-4-flash', label: 'GLM-4 Flash' },
  { value: 'glm-4-long', label: 'GLM-4 Long (长文)' }, { value: 'glm-5v-turbo', label: 'GLM-5V-Turbo (视觉推理)' }, { value: 'moonshot-v1-auto', label: 'Kimi K2 (Moonshot)' },
  { value: 'kimi-k2.5', label: 'Kimi K2.5' }, { value: 'moonshot-v1-128k', label: 'Kimi 128K' }, { value: 'MiniMax-M2.5', label: 'MiniMax M2.5' },
  { value: 'MiniMax-M2.7', label: 'MiniMax M2.7' }, { value: 'claude-sonnet-4-20250514', label: 'Claude Sonnet 4' }, { value: 'claude-opus-4-20250514', label: 'Claude Opus 4' },
  { value: 'claude-haiku-4-20250514', label: 'Claude Haiku 4' }
]

const supportedProviders = [
  { name: 'OpenAI', base_url: 'https://api.openai.com/v1', models: 'gpt-4o, gpt-4o-mini, o3, o4-mini' },
  { name: 'DeepSeek', base_url: 'https://api.deepseek.com/v1', models: 'deepseek-chat, deepseek-v3.2, deepseek-reasoner' },
  { name: '通义千问(阿里)', base_url: 'https://dashscope.aliyuncs.com/compatible-mode/v1', models: 'qwen-max, qwen3.6-plus, qwen3.5-plus, qwen3.5-omni, qwen-vl-max, wanx2.7-image' },
  { name: 'Moonshot(Kimi)', base_url: 'https://api.moonshot.cn/v1', models: 'moonshot-v1-auto, kimi-k2.5, moonshot-v1-128k' },
  { name: '智谱AI(GLM)', base_url: 'https://open.bigmodel.cn/api/paas/v4', models: 'glm-5, glm-4-plus, glm-5v-turbo, glm-4-flash, glm-4-long' },
  { name: 'MiniMax', base_url: 'https://api.minimax.chat/v1', models: 'MiniMax-M2.5, MiniMax-M2.7' },
  { name: 'Anthropic(Claude)', base_url: 'https://api.anthropic.com/v1', models: 'claude-sonnet-4-20250514, claude-haiku-4-20250514' }
]

async function fetchConfig() {
  try {
    const res = await api.get('/settings/ai-config')
    const config = res.data.config || []
    if (config.length > 0) {
      aiProviders.splice(0, aiProviders.length, ...config.map((c: any) => ({ ...c, _showKey: false, models: c.models || [] })))
    }
  } catch (e) { console.error(e) }
}
function addProvider() { aiProviders.push({ provider: '', display_name: '', base_url: '', api_key: '', _showKey: false, models: [], default_model: '' }) }
function removeProvider(index: number) { aiProviders.splice(index, 1) }

async function saveConfig() {
  for (let i = 0; i < aiProviders.length; i++) {
    const p = aiProviders[i]
    if (!p.base_url || !p.api_key || !p.models.length) {
      ElMessage.warning('第'+(i+1)+'个服务商配置不完整')
      return
    }
  }
  saving.value = true
  try {
    await api.put('/settings/ai-config', { providers: aiProviders })
    ElMessage.success('AI配置已保存')
  } catch (e) {} finally { saving.value = false }
}

async function testConnection() {
  testing.value = true
  try {
    const provider = aiProviders[0]
    if (!provider.base_url || !provider.api_key || !provider.default_model) {
      ElMessage.warning('请先填写完整的 API 地址、API Key 和默认模型')
      return
    }
    ElMessage.info('正在测试: ' + (provider.display_name || provider.provider) + ' / ' + provider.default_model)
    const res = await api.post('/settings/ai-test', { base_url: provider.base_url, api_key: provider.api_key, default_model: provider.default_model, message: '你好' })
    if (res.data.success) {
      ElMessage.success(res.data.message)
    } else {
      ElMessage.error(res.data.error || '连接失败')
    }
  } catch (e: any) {
    const response = e.response
    const data = response && response.data ? response.data : null
    const error = data && data.error ? data.error : null
    const detail = data && data.detail ? data.detail : null
    ElMessage.error(translateError(error || detail || e.message || '连接失败'))
  } finally { testing.value = false }
}

function setActive(index: number) {
  if (index === activeProviderIndex.value) return
  const temp = aiProviders[0]
  aiProviders[0] = aiProviders[index]
  aiProviders[index] = temp
  activeProviderIndex.value = 0
  api.put('/settings/ai-config', { providers: [...aiProviders] }).catch(() => {})
}

function copyKey(key: string) {
  if (!key) return
  navigator.clipboard.writeText(key).then(() => {
    ElMessage.success('API Key 已复制到剪贴板')
  }).catch(() => {
    const ta = document.createElement('textarea')
    ta.value = key
    ta.style.position = 'fixed'
    ta.style.opacity = '0'
    document.body.appendChild(ta)
    ta.select()
    document.execCommand('copy')
    document.body.removeChild(ta)
    ElMessage.success('API Key 已复制到剪贴板')
  })
}

const errorMap: Record<string, string> = {
  'authentication': 'API Key 认证失败，请检查 API Key 是否正确', 'auth': 'API Key 认证失败，请检查 API Key 是否正确',
  'invalid api key': 'API Key 无效，请确认是否复制完整', 'incorrect api key': 'API Key 错误，请重新填写',
  'unauthorized': '认证未通过(401)，请检查 API Key 是否正确', 'forbidden': '访问被拒绝(403)，请确认账户权限',
  'not found': '接口地址不存在(404)，请检查 API 地址是否正确', 'rate limit': '请求频率超限，请稍后再试',
  'quota': 'API 配额/余额不足，请充值或检查账户额度', 'timeout': '连接超时，请检查网络或 API 地址是否可访问',
  'connection': '网络连接失败，请检查 API 地址和网络', 'server error': 'AI 服务商内部错误，请稍后重试',
  'model not found': '模型不存在，请在可用模型中选择正确的模型', 'context length': '内容超出模型上下文长度限制，请缩短文本',
  'governor': 'API 网关拒绝请求，请检查 API Key 和账户状态',
}
function translateError(msg: string): string { const lower = msg.toLowerCase(); for (const [eng, cn] of Object.entries(errorMap)) { if (lower.includes(eng)) return cn }; return msg }

function formatTime(s: string | null): string {
  if (!s) return '-'
  const d = new Date(s)
  return `${d.getFullYear()}-${String(d.getMonth()+1).padStart(2,'0')}-${String(d.getDate()).padStart(2,'0')} ${String(d.getHours()).padStart(2,'0')}:${String(d.getMinutes()).padStart(2,'0')}`
}

const feishuConfig = ref<any>({ has_config: false, app_id: '', default_chat_id: '', chat_ids: [] as string[] })
const feishuForm = reactive({ app_id: '', app_secret: '', default_chat_id: '', chat_ids: [''] as string[] })
const feishuSaving = ref(false)
const feishuSaved = ref(false)
const feishuTesting = ref(false)
const feishuHistory = ref<any[]>([])
const feishuHistoryLoaded = ref(false)

function addChatId() { feishuForm.chat_ids.push('') }

onMounted(() => {
  fetchConfig()
  fetchFeishuConfig()
  fetchFeishuHistory()
})

async function fetchFeishuConfig() {
  try {
    const res = await api.get('/announcements/feishu/config')
    feishuConfig.value = res.data
  } catch (e) { /* ignore */ }
}

async function fetchFeishuHistory() {
  try {
    const res = await api.get('/announcements/feishu/configs/history')
    feishuHistory.value = res.data.items || []
  } catch (e) { /* ignore */ }
  finally { feishuHistoryLoaded.value = true }
}

async function deleteFeishuConfig(row: any) {
  try {
    await api.delete(`/announcements/feishu/config/${encodeURIComponent(row.app_id)}`)
    ElMessage.success('飞书配置已删除')
    fetchFeishuConfig()
    fetchFeishuHistory()
  } catch (e: any) {
    const response = e.response
    const data = response && response.data ? response.data : null
    const detail = data && data.detail ? data.detail : null
    ElMessage.error(detail || '删除失败')
  }
}

async function saveFeishuConfig() {
  if (!feishuForm.app_id.trim()) { ElMessage.warning('请输入 App ID'); return }
  if (!feishuForm.app_secret.trim()) { ElMessage.warning('请输入 App Secret'); return }
  const validChats = feishuForm.chat_ids.map(c => c.trim()).filter(Boolean)
  if (validChats.length === 0) { ElMessage.warning('请至少输入一个群聊 ID'); return }
  feishuSaving.value = true
  feishuSaved.value = false
  try {
    const res: any = await api.post('/announcements/feishu/config', {
      app_id: feishuForm.app_id,
      app_secret: feishuForm.app_secret,
      default_chat_id: validChats[0]
    })
    const resData = res.data ? res.data : null
    const detail = resData && resData.detail ? resData.detail : {}
    if (detail.code === 'unchanged') {
      ElMessage.info('配置未变化，无需重复保存')
    } else {
      const message = resData && resData.message ? resData.message : '飞书配置已保存'
      ElMessage.success(message)
      feishuSaved.value = true
    }
    feishuForm.app_id = ''
    feishuForm.app_secret = ''
    feishuForm.default_chat_id = ''
    feishuForm.chat_ids = ['']
    fetchFeishuConfig()
    fetchFeishuHistory()
  } catch (e: any) {
    const response = e.response
    const status = response && response.status ? response.status : null
    const data = response && response.data ? response.data : null
    const detail = data && data.detail ? data.detail : null
    if (typeof detail === 'string' && detail.includes('已被使用')) {
      ElMessage.warning(detail)
    } else if (status === 409) {
      ElMessage.warning(detail || '该 App ID 已配置过，如需更换群聊请直接修改群聊 ID')
    } else {
      ElMessage.error(detail || '保存失败')
    }
  } finally { feishuSaving.value = false }
}

async function testFeishuConnection() {
  if (!feishuForm.app_id.trim()) { ElMessage.warning('请先输入 App ID'); return }
  if (!feishuForm.app_secret.trim()) { ElMessage.warning('请先输入 App Secret'); return }
  feishuTesting.value = true
  try {
    const res: any = await api.post('/announcements/feishu/test', {
      app_id: feishuForm.app_id,
      app_secret: feishuForm.app_secret
    })
    if (res.data.success) {
      ElMessage.success(res.data.message || '飞书连接成功')
    } else {
      ElMessage.error(res.data.error || '连接失败')
    }
  } catch (e: any) {
    const response = e.response
    const data = response && response.data ? response.data : null
    const detail = data && data.detail ? data.detail : null
    ElMessage.error(detail || e.message || '测试连接失败')
  } finally { feishuTesting.value = false }
}
</script>

<style scoped>
.provider-card{border:1px solid rgba(22,119,255,0.12);border-radius:12px;padding:18px;margin-bottom:16px;background:linear-gradient(135deg,#ffffff 0%,#fafcff 100%);transition:all .25s ease}
.providers-scroll-wrap{max-height:520px;overflow-y:auto;padding-right:4px}
.provider-card.is-active{border-color:#67c23a;background:linear-gradient(135deg,#f0f9eb 0%,#fff 50%);box-shadow:0 1px 8px rgba(103,194,58,.12)}
.provider-card:hover{box-shadow:0 4px 16px rgba(0,82,217,0.08);border-color:rgba(22,119,255,0.2)}
.current-provider-bar{display:flex;align-items:center;gap:8px;margin-bottom:16px;padding:10px 14px;background:rgba(240,247,255,0.5);border-radius:8px;border:1px solid rgba(22,119,255,0.08)}
.cp-label{font-size:13px;color:var(--text-regular);font-weight:600;white-space:nowrap}
.cp-dot{display:inline-block;width:8px;height:8px;border-radius:50%;background:#c0c4cc;flex-shrink:0}
.cp-dot.is-active{background:#67c23a;box-shadow:0 0 4px rgba(103,194,58,.5)}
.active-badge{font-size:11px;font-weight:600;color:#67c23a;margin-right:6px}
.provider-header{display:flex;justify-content:space-between;align-items:center;margin-bottom:14px;padding-bottom:12px;border-bottom:1px solid rgba(22,119,255,0.08)}
.provider-header h4{font-size:15px;color:var(--text-primary);margin:0;display:flex;align-items:center;font-weight:700}
.provider-header-actions{display:flex;align-items:center;gap:4px}
.key-toggle{cursor:pointer;font-size:14px;opacity:.6;transition:opacity .2s;user-select:none;padding:2px 4px}
.key-toggle:hover{opacity:1}
.key-full-text{font-size:11px;color:#909399;margin-top:4px;line-height:1.4}
.key-copy-hint{color:#c0c4cc}
.key-full-text a{color:#409EFF;cursor:pointer;text-decoration:none}
.key-full-text a:hover{text-decoration:underline}
.help-section h4{font-size:14px;color:var(--text-primary);margin-bottom:10px;font-weight:700}
.save-hint { color: #67C23A; font-size: 12px; margin-left: 8px; }
.feishu-tips { margin-top: 12px; padding: 12px 16px; background: rgba(240,247,255,0.5); border-radius: 8px; font-size: 12px; color: var(--text-secondary); line-height: 1.8; border: 1px solid rgba(22,119,255,0.08); }
.feishu-tips p { margin: 0; }
.feishu-tips a { color: #409EFF; text-decoration: none; }
.right-help-card { display: flex; flex-direction: column; }
.right-help-card .el-card__body { display: flex; flex-direction: column; flex: 1 1 auto; overflow-y: auto; max-height: calc(100vh - 280px); }
.feishu-history-right-card { flex-shrink: 0; }
.history-scroll-wrap { max-height: 260px; overflow-y: auto; }
.empty-text { color: #909399; font-size: 13px; }
</style>