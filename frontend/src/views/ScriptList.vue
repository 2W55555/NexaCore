<template>
  <div class="script-list-page page-wrapper">
    <el-card shadow="hover">
      <template #header>
        <div style="display: flex; justify-content: space-between; align-items: center;">
          <span><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="vertical-align:-2px"><path d="M14 2H6C4.9 2 4 2.9 4 4V20C4 21.1 4.9 22 6 22H18C19.1 22 20 21.1 20 20V8L14 2Z"/><polyline points="14 2 14 8 20 8"/></svg> 脚本库</span>
          <el-button type="primary" @click="$router.push('/generate')">
            生成新脚本
          </el-button>
        </div>
      </template>

      <!-- 筛选栏 -->
      <div class="filter-bar">
        <el-input
          v-model="filters.keyword"
          placeholder="搜索主题/内容..."
          clearable
          style="width: 240px"
          prefix-icon="Search"
          @clear="fetchScripts"
          @keyup.enter="fetchScripts"
        />
        <el-select v-model="filters.style_type" placeholder="风格筛选" clearable style="width: 160px" @change="fetchScripts">
          <el-option label="豪爽促销型" value="豪爽促销型" />
          <el-option label="专业避坑型" value="专业避坑型" />
          <el-option label="温馨家庭型" value="温馨家庭型" />
          <el-option label="技术解析型" value="技术解析型" />
        </el-select>
        <el-checkbox v-model="filters.is_favorited" label="仅看收藏" @change="fetchScripts" />
        <el-button @click="handleExportSelected" :disabled="selectedIds.length === 0">批量导出</el-button>
      </div>

      <!-- 表格 -->
      <el-table
        :data="scripts"
        v-loading="loading"
        stripe
        @selection-change="handleSelectionChange"
      >
        <el-table-column type="selection" width="45" />
        <el-table-column prop="id" label="ID" width="70" />
        <el-table-column prop="model.model_name" label="车型" width="180" show-overflow-tooltip />
        <el-table-column prop="style_type" label="风格" width="120">
          <template #default="{ row }">
            <el-tag size="small">{{ row.style_type }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="topic" label="主题" min-width="180" show-overflow-tooltip />
        <el-table-column prop="similarity_score" label="相似度" width="90" align="center">
          <template #default="{ row }">
            <span :class="{ 'high-sim': Number(row.similarity_score) > 0.7 }">
              {{ (Number(row.similarity_score) * 100).toFixed(1) }}%
            </span>
          </template>
        </el-table-column>
        <el-table-column prop="is_favorited" label="收藏" width="70" align="center">
          <template #default="{ row }">
            <span>{{ row.is_favorited ? '★' : '☆' }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="生成时间" width="170">
          <template #default="{ row }">{{ formatTime(row.created_at) }}</template>
        </el-table-column>
        <el-table-column label="操作" width="150" fixed="right">
          <template #default="{ row }">
            <div class="action-btns-2x2">
              <el-button link type="primary" size="small" @click="$router.push(`/scripts/${row.id}`)">查看</el-button>
              <el-button link type="success" size="small" @click="handleExportSingle(row)">导出</el-button>
              <el-button link size="small" @click="sendToFeishu(row)">飞书</el-button>
              <el-popconfirm title="确定删除此脚本？" @confirm="handleDelete(row)">
                <template #reference><el-button link type="danger" size="small">删除</el-button></template>
              </el-popconfirm>
            </div>
          </template>
        </el-table-column>
      </el-table>

      <!-- 分页 -->
      <div class="pagination-wrap">
        <el-pagination
          v-model:current-page="pagination.page"
          v-model:page-size="pagination.pageSize"
          :total="pagination.total"
          :page-sizes="[10, 20, 50]"
          layout="total, sizes, prev, pager, next, jumper"
          @size-change="fetchScripts"
          @current-change="fetchScripts"
        />
      </div>
    </el-card>

    <!-- 飞书发送对话框 -->
    <el-dialog v-model="feishuDialogVisible" title="发送至飞书" width="560px" destroy-on-close>
      <div style="margin-bottom: 12px;"><b>脚本：</b>{{ (feishuTarget && feishuTarget.topic) ? feishuTarget.topic : (feishuTarget && feishuTarget.id ? '#' + feishuTarget.id : '') }}</div>
      <div v-if="feishuLoading" style="text-align: center; padding: 20px;">
        <el-icon class="is-loading"><Loading /></el-icon>
        <span style="margin-left: 8px;">正在加载飞书配置...</span>
      </div>
      <el-form v-else label-width="90px">
        <el-form-item label="飞书应用">
          <el-select v-model="feishuAppId" placeholder="选择飞书应用" filterable clearable @change="onFeishuAppChange">
            <el-option v-for="app in feishuApps" :key="app.app_id" :label="app.app_id" :value="app.app_id" />
          </el-select>
          <div v-if="!feishuApps.length" style="font-size: 12px; color: #E6A23C; margin-top: 4px;">
            暂无已配置的飞书应用，请先在 系统设置 → 飞书集成配置 中添加
          </div>
        </el-form-item>
        <el-form-item label="目标群聊">
          <el-select v-model="feishuChatId" placeholder="选择已配置的群聊ID" filterable clearable :disabled="!feishuCurrentChatIds.length">
            <el-option v-for="cid in feishuCurrentChatIds" :key="cid" :label="cid" :value="cid" />
            <el-option v-if="!feishuCurrentChatIds.length && (feishuAppId || feishuApps.length)" label="该应用暂无群聊" disabled value="" />
            <el-option v-if="!feishuCurrentChatIds.length && !feishuApps.length" label="请先配置应用" disabled value="" />
          </el-select>
          <div v-if="feishuAppId && !feishuCurrentChatIds.length" style="font-size: 12px; color: #909399; margin-top: 4px;">
            该飞书应用暂未关联群聊，请在系统设置中为该应用保存群聊ID
          </div>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="feishuDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="feishuSending" :disabled="feishuLoading" @click="confirmSendFeishu">确认发送</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import api from '@/api'
import { ElMessage } from 'element-plus'
import { Loading } from '@element-plus/icons-vue'

const router = useRouter()
const loading = ref(false)
const scripts = ref<any[]>([])
const selectedIds = ref<number[]>([])

const filters = reactive({
  keyword: '',
  style_type: '',
  is_favorited: false
})

const pagination = reactive({
  page: 1,
  pageSize: 20,
  total: 0
})

onMounted(() => fetchScripts())

async function fetchScripts() {
  loading.value = true
  try {
    const params: any = {
      page: pagination.page,
      pageSize: pagination.pageSize
    }
    if (filters.keyword) params.keyword = filters.keyword
    if (filters.style_type) params.style_type = filters.style_type
    if (filters.is_favorited) params.is_favorited = 1

    const res = await api.get('/scripts', { params })
    scripts.value = res.data.items || []
    pagination.total = res.data.total || 0
  } catch (e) {
    console.error(e)
  } finally {
    loading.value = false
  }
}

function handleSelectionChange(rows: any[]) {
  selectedIds.value = rows.map(r => r.id)
}

async function toggleFavorite(row: any) {
  try {
    const res = await api.post(`/scripts/${row.id}/favorite`)
    row.is_favorited = res.data.is_favorited
  } catch (e) { /* ignore */ }
}

async function handleDelete(row: any) {
  try {
    await api.delete(`/scripts/${row.id}`)
    ElMessage.success('已删除')
    fetchScripts()
  } catch (e) { /* ignore */ }
}

async function handleExportSingle(row: any) {
  try {
    const res = await api.post('/scripts/export', [row.id], { responseType: 'blob' })
    downloadBlob(res.data, `脚本_${row.id}.xlsx`)
    ElMessage.success('导出成功')
  } catch (e) {
    ElMessage.error('导出失败')
  }
}

async function handleExportSelected() {
  try {
    const res = await api.post('/scripts/export', selectedIds.value, { responseType: 'blob' })
    downloadBlob(res.data, `批量脚本_${Date.now()}.xlsx`)
    ElMessage.success(`成功导出${selectedIds.value.length}条脚本`)
  } catch (e) {
    ElMessage.error('导出失败')
  }
}

const feishuDialogVisible = ref(false)
const feishuTarget = ref<any>(null)
const feishuAppId = ref('')
const feishuChatId = ref('')
const feishuSending = ref(false)
const feishuApps = ref<{ app_id: string; chat_ids: string[] }[]>([])
const feishuDefaultChatIds = ref<string[]>([])
const feishuLoading = ref(false)

const feishuCurrentChatIds = computed(() => {
  if (feishuAppId.value) {
    const app = feishuApps.value.find(a => a.app_id === feishuAppId.value)
    return app ? app.chat_ids : []
  }
  return feishuDefaultChatIds.value || []
})

function onFeishuAppChange(appId: string) {
  feishuChatId.value = ''
  if (appId) {
    const app = feishuApps.value.find(a => a.app_id === appId)
    const chatIds = app && app.chat_ids ? app.chat_ids : []
    if (chatIds.length === 1) {
      feishuChatId.value = chatIds[0]
    } else if (chatIds.length === 0) {
      ElMessage.info('该应用暂未配置群聊，请在系统设置中补充')
    }
  }
}

async function sendToFeishu(row: any) {
  feishuTarget.value = row
  feishuAppId.value = ''
  feishuChatId.value = ''
  feishuApps.value = []
  feishuDefaultChatIds.value = []
  feishuLoading.value = true
  try {
    const res: any = await api.get('/announcements/feishu/config')
    const data = res.data || {}
    console.log('[Feishu] config response:', JSON.stringify(data))
    feishuApps.value = data.apps || []
    feishuDefaultChatIds.value = data.chat_ids || []
    if (feishuApps.value.length === 1) {
      feishuAppId.value = feishuApps.value[0].app_id
      onFeishuAppChange(feishuAppId.value)
    } else if (!feishuApps.value.length && feishuDefaultChatIds.value.length === 1) {
      feishuChatId.value = feishuDefaultChatIds.value[0]
    } else if (feishuApps.value.length > 1) {
      console.log(`[Feishu] ${feishuApps.value.length} apps available, waiting for user selection`)
    }
  } catch (e: any) {
    console.error('[Feishu] load config error:', e)
    ElMessage.error('加载飞书配置失败')
  } finally {
    feishuLoading.value = false
  }
  feishuDialogVisible.value = true
}

async function confirmSendFeishu() {
  if (!feishuTarget.value) return
  const row = feishuTarget.value
  if (!feishuApps.value.length && !feishuDefaultChatIds.value.length) {
    ElMessage.warning('请先在系统设置中配置飞书应用')
    return
  }
  if (feishuAppId.value && !feishuChatId.value && feishuCurrentChatIds.value.length > 0) {
    ElMessage.warning('请选择目标群聊')
    return
  }
  if (!feishuAppId.value && !feishuChatId.value && feishuCurrentChatIds.value.length > 0) {
    ElMessage.warning('请选择目标群聊')
    return
  }
  feishuSending.value = true
  try {
    const payload = { task_type: 'script', source_id: row.id, chat_id: feishuChatId.value || '', app_id: feishuAppId.value || '' }
    console.log('[Feishu] send payload:', JSON.stringify(payload))
    const res = await api.post('/announcements/feishu/send', payload)
    ElMessage.success(res.data.message || '已发送至飞书')
    feishuDialogVisible.value = false
  } catch (e: any) {
    const response = e.response
    const status = response && response.status ? response.status : null
    const data = response && response.data ? response.data : null
    console.error('[Feishu] send error:', status, data)
    const detail = data && data.detail ? data.detail : null
    if (typeof detail === 'object' && detail !== null) {
      ElMessage.error(Array.isArray(detail) ? detail.map((d: any) => d.message || d.msg || JSON.stringify(d)).join('; ') : JSON.stringify(detail))
    } else if (detail && (detail.includes('配置') || detail.includes('凭证'))) {
      ElMessage.warning('请先在 AI配置 中配置飞书应用凭证')
    } else {
      ElMessage.error(detail || '发送失败')
    }
  } finally {
    feishuSending.value = false
  }
}

function downloadBlob(data: any, filename: string) {
  const url = window.URL.createObjectURL(new Blob([data]))
  const link = document.createElement('a')
  link.href = url
  link.download = filename
  link.click()
  window.URL.revokeObjectURL(url)
}

function formatTime(timeStr: string): string {
  return timeStr ? new Date(timeStr).toLocaleString('zh-CN') : ''
}
</script>

<style scoped>
.filter-bar { display: flex; gap: 12px; align-items: center; margin-bottom: 16px; padding-bottom: 16px; border-bottom: 1px solid rgba(22,119,255,0.08); }
.pagination-wrap { display: flex; justify-content: flex-end; margin-top: 16px; }
.action-btns-2x2 { display: grid; grid-template-columns: 1fr 1fr; gap: 0; width: fit-content; }
.action-btns-2x2 .el-button { padding: 4px 6px !important; font-size: 12px; }
.high-sim { color: #F56C6C; font-weight: 600; }
</style>
