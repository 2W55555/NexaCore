<template>
  <div class="trial-users-page page-wrapper">
    <el-card shadow="hover">
      <template #header>
        <div style="display: flex; align-items: center; justify-content: space-between;">
          <div style="display: flex; align-items: center; gap: 8px;">
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M17 21V19C17 16.79 15.21 15 13 15H5C2.79 15 1 16.79 1 19V21"/><path d="M9 11C11.21 11 13 9.21 13 7C13 4.79 11.21 3 9 3C6.79 3 5 4.79 5 7C5 9.21 6.79 11 9 11Z"/><path d="M23 21V19C22.99 17.14 21.72 15.52 20 15.06"/></svg>
            <span>体验账号管理</span>
            <el-tag size="small" type="info" effect="plain">共 {{ trialTotal }} 个账号</el-tag>
          </div>
          <el-button type="primary" @click="showCreateDialog = true">+ 创建体验账号</el-button>
        </div>
      </template>

      <!-- 搜索栏 -->
      <div style="margin-bottom: 16px;">
        <el-input v-model="searchKeyword" placeholder="搜索用户名..." clearable style="width: 260px;" @clear="fetchTrialUsers" @keyup.enter="fetchTrialUsers">
          <template #prefix><el-icon><Search /></el-icon></template>
        </el-input>
      </div>

      <!-- 账号列表 -->
      <el-table :data="trialUsers" v-loading="trialLoading" stripe style="width: 100%" empty-text="暂无体验账号">
        <el-table-column prop="username" label="用户名" width="140">
          <template #default="{ row }"><strong>{{ row.username }}</strong></template>
        </el-table-column>
        <el-table-column label="状态" width="110" align="center">
          <template #default="{ row }">
            <el-tag v-if="calcRemaining(row.expire_at) <= 0" type="danger" size="small" effect="light">❌ 已过期</el-tag>
            <el-tag v-else-if="calcRemaining(row.expire_at) > 0 && calcRemaining(row.expire_at) < 3600000" type="warning" size="small" effect="light">⚠️ 即将到期</el-tag>
            <el-tag v-else type="success" size="small" effect="light">✅ 正常</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="剩余时间" width="130" align="center">
          <template #default="{ row }">
            <span v-if="!row.expire_at || calcRemaining(row.expire_at) <= 0" style="color: #F56C6C; font-weight: 600;">已过期</span>
            <span v-else :style="{ color: calcRemaining(row.expire_at) < 3600000 ? '#E6A23C' : calcRemaining(row.expire_at) < 18000000 ? '#E6A23C' : '#67C23A', fontWeight: 600 }">
              {{ formatCountdown(calcRemaining(row.expire_at)) }}
            </span>
          </template>
        </el-table-column>
        <el-table-column prop="expire_at" label="过期时间" width="175">
          <template #default="{ row }">{{ row.expire_at ? formatDateFull(row.expire_at) : '-' }}</template>
        </el-table-column>
        <el-table-column prop="created_by_name" label="创建者" width="110" />
        <el-table-column prop="created_at" label="创建时间" width="175">
          <template #default="{ row }">{{ formatDateFull(row.created_at) }}</template>
        </el-table-column>
        <el-table-column label="操作" width="220" fixed="right">
          <template #default="{ row }">
            <el-button type="warning" link size="small" @click="openExtendDialog(row)">续期</el-button>
            <el-popconfirm title="确定删除此体验账号？删除后无法恢复" @confirm="deleteTrialUser(row.id)">
              <template #reference><el-button type="danger" link size="small">删除</el-button></template>
            </el-popconfirm>
          </template>
        </el-table-column>
      </el-table>

      <!-- 分页 -->
      <div style="margin-top: 16px; display: flex; justify-content: flex-end;" v-if="trialTotal > pageSize">
        <el-pagination v-model:current-page="currentPage" :page-size="pageSize" :total="trialTotal" layout="prev, pager, next" small @current-change="fetchTrialUsers" />
      </div>
    </el-card>

    <!-- 创建弹窗 -->
    <el-dialog v-model="showCreateDialog" title="创建体验账号" width="480px" :close-on-click-modal="false">
      <el-form :model="createForm" label-width="100px" :rules="createRules" ref="createFormRef">
        <el-form-item label="用户名" prop="username">
          <el-input v-model="createForm.username" placeholder="输入用户名（3-50字符）" />
        </el-form-item>
        <el-form-item label="密码" prop="password">
          <el-input v-model="createForm.password" type="password" placeholder="输入密码（至少6位）" show-password />
        </el-form-item>
        <el-form-item label="体验时长" prop="trial_hours">
          <el-select v-model="createForm.trial_hours" style="width: 100%" placeholder="选择体验时长">
            <el-option value="0.0167" label="🔬 1 分钟（测试）" />
            <el-option value="0.0833" label="⏱️ 5 分钟（测试）" />
            <el-option value="0.25" label="⏱️ 15 分钟（测试）" />
            <el-option value="0.5" label="⏱️ 30 分钟（测试）" />
            <el-option value="1" label="1 小时" />
            <el-option value="2" label="2 小时" />
            <el-option value="6" label="6 小时" />
            <el-option value="12" label="12 小时" />
            <el-option value="24" label="1 天（24小时）" />
            <el-option value="48" label="2 天（48小时）" />
            <el-option value="72" label="3 天（72小时）" />
            <el-option value="168" label="7 天（168小时）" />
            <el-option value="720" label="30 天（720小时）" />
          </el-select>
        </el-form-item>
        <el-form-item label="备注说明">
          <el-input v-model="createForm.remark" type="textarea" :rows="2" placeholder="可选，记录用途或备注信息" maxlength="200" show-word-limit />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showCreateDialog = false">取消</el-button>
        <el-button type="primary" @click="createTrialUser" :loading="creating">创建</el-button>
      </template>
    </el-dialog>

    <!-- 续期弹窗 -->
    <el-dialog v-model="showExtendDialog" title="延长体验时间" width="420px" :close-on-click-modal="false">
      <div style="padding: 12px 0;">
        <p style="margin-bottom: 16px;">用户：<strong>{{ extendTarget?.username }}</strong></p>
        <p style="margin-bottom: 12px; color: #606266; font-size: 13px;">当前过期时间：<strong>{{ extendTarget?.expire_at ? formatDateFull(extendTarget.expire_at) : '-' }}</strong></p>
        <el-form label-width="80px">
          <el-form-item label="延长时间">
            <el-select v-model="extendHours" style="width: 100%">
              <el-option value="0.0833" label="5 分钟" />
              <el-option value="0.25" label="15 分钟" />
              <el-option value="0.5" label="30 分钟" />
              <el-option value="1" label="1 小时" />
              <el-option value="2" label="2 小时" />
              <el-option value="6" label="6 小时" />
              <el-option value="24" label="1 天" />
              <el-option value="72" label="3 天" />
              <el-option value="168" label="7 天" />
              <el-option value="720" label="30 天" />
            </el-select>
          </el-form-item>
        </el-form>
      </div>
      <template #footer>
        <el-button @click="showExtendDialog = false">取消</el-button>
        <el-button type="primary" @click="extendTrialUser" :loading="extending">确认延期</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted, onUnmounted } from 'vue'
import api from '@/api'
import { ElMessage } from 'element-plus'
import { Search } from '@element-plus/icons-vue'

const trialUsers = ref<any[]>([])
const trialTotal = ref(0)
const trialLoading = ref(false)
const searchKeyword = ref('')
const currentPage = ref(1)
const pageSize = 20

const showCreateDialog = ref(false)
const creating = ref(false)
const createFormRef = ref()
const createForm = reactive({
  username: '',
  password: '',
  trial_hours: '0.0167',
  remark: ''
})
const createRules = {
  username: [{ required: true, message: '请输入用户名', trigger: 'blur' }, { min: 3, max: 50, message: '3-50个字符', trigger: 'blur' }],
  password: [{ required: true, message: '请输入密码', trigger: 'blur' }, { min: 6, message: '至少6位', trigger: 'blur' }],
  trial_hours: [{ required: true, message: '请选择体验时长', trigger: 'change' }]
}

const showExtendDialog = ref(false)
const extending = ref(false)
const extendTarget = ref<any>(null)
const extendHours = ref('1')
let refreshTimer: ReturnType<typeof setInterval> | null = null

onMounted(() => {
  fetchTrialUsers()
  refreshTimer = setInterval(fetchTrialUsers, 30000)
})

onUnmounted(() => {
  if (refreshTimer) clearInterval(refreshTimer)
})

function calcRemaining(expireAt: string | null): number {
  if (!expireAt) return 0
  return new Date(expireAt).getTime() - Date.now()
}

function formatCountdown(ms: number): string {
  if (ms <= 0) return '已过期'
  const totalSeconds = Math.max(0, Math.floor(ms / 1000))
  const days = Math.floor(totalSeconds / 86400)
  const hours = Math.floor((totalSeconds % 86400) / 3600)
  const minutes = Math.floor((totalSeconds % 3600) / 60)
  const seconds = totalSeconds % 60
  if (days > 0) return days + '天' + (hours > 0 ? hours + '时' : '')
  if (hours > 0) return hours + '时' + (minutes > 0 ? minutes + '分' : '')
  if (minutes > 0) return minutes + '分' + (seconds > 0 ? seconds + '秒' : '')
  return seconds + '秒'
}

function formatDateFull(dateStr: string): string {
  const d = new Date(dateStr)
  const pad = (n: number) => String(n).padStart(2, '0')
  return d.getFullYear() + '-' + pad(d.getMonth() + 1) + '-' + pad(d.getDate()) + ' ' + pad(d.getHours()) + ':' + pad(d.getMinutes()) + ':' + pad(d.getSeconds())
}

async function fetchTrialUsers() {
  trialLoading.value = true
  try {
    const params: any = { page: currentPage.value, page_size: pageSize }
    if (searchKeyword.value.trim()) params.keyword = searchKeyword.value.trim()
    const res = await api.get('/auth/trial-users', { params })
    trialUsers.value = res.data.items || []
    trialTotal.value = res.data.total || 0
  } catch (e) {
    console.error(e)
  } finally {
    trialLoading.value = false
  }
}

async function createTrialUser() {
  if (!createFormRef.value) return
  try {
    await createFormRef.value.validate()
  } catch {
    return
  }
  creating.value = true
  try {
    const payload = {
      ...createForm,
      trial_hours: Number(createForm.trial_hours)
    }
    await api.post('/auth/trial-users', payload)
    ElMessage.success('体验账号创建成功')
    showCreateDialog.value = false
    createForm.username = ''
    createForm.password = ''
    createForm.remark = ''
    createForm.trial_hours = '0.0167'
    fetchTrialUsers()
  } catch (e: any) {
    ElMessage.error(e.response?.data?.detail || '创建失败')
  } finally {
    creating.value = false
  }
}

async function deleteTrialUser(id: number) {
  try {
    await api.delete('/auth/trial-users/' + id)
    ElMessage.success('已删除')
    fetchTrialUsers()
  } catch (e: any) {
    ElMessage.error(e.response?.data?.detail || '删除失败')
  }
}

function openExtendDialog(row: any) {
  extendTarget.value = row
  extendHours.value = '1'
  showExtendDialog.value = true
}

async function extendTrialUser() {
  if (!extendTarget.value) return
  extending.value = true
  try {
    const res = await api.put('/auth/trial-users/' + extendTarget.value.id + '/extend?extra_hours=' + Number(extendHours.value))
    ElMessage.success(res.data.message)
    showExtendDialog.value = false
    fetchTrialUsers()
  } catch (e: any) {
    ElMessage.error(e.response?.data?.detail || '续期失败')
  } finally {
    extending.value = false
  }
}
</script>

<style scoped>
.trial-users-page {
}
</style>