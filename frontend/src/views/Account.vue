<template>
  <div class="account-page page-wrapper">
    <!-- ========== 个人信息区 ========== -->
    <div class="profile-section">
      <!-- 动态背景层 -->
      <div class="profile-bg">
        <div class="aurora"></div>
        <div class="orb orb-1"></div>
        <div class="orb orb-2"></div>
        <div class="orb orb-3"></div>
      </div>

      <!-- 内容层 -->
      <!-- 头像 -->
      <div class="avatar-box">
          <div class="avatar-wrapper" @click="triggerUpload">
            <el-avatar :size="90" :src="avatarUrl" v-if="userStore.userInfo && userStore.userInfo.avatar">
              {{ (userStore.userInfo.username || 'U')[0].toUpperCase() }}
            </el-avatar>
            <el-avatar :size="90" :style="{ background: userStore.userInfo && userStore.userInfo.role === 'admin' ? '#67C23A' : '#409EFF' }" v-else>
              {{ (userStore.userInfo.username || 'U')[0].toUpperCase() }}
            </el-avatar>
            <div class="avatar-mask"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M23 19a2 2 0 0 1-2 2H3a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h4l2-3h6l2 3h4a2 2 0 0 1 2 2z"/><circle cx="12" cy="13" r="4"/></svg></div>
          </div>
        <input ref="fileInput" type="file" accept=".jpg,.jpeg,.png,.gif,.webp" style="display:none;" @change="handleAvatarChange" />
        <span class="avatar-tip">点击更换</span>
        <el-button v-if="userStore.userInfo && userStore.userInfo.avatar" size="small" text type="danger" @click="handleDeleteAvatar">删除</el-button>
      </div>

      <!-- 用户信息 -->
      <div class="info-box">
        <div class="name-row">
          <h2>{{ (userStore.userInfo && userStore.userInfo.username) ? userStore.userInfo.username : '-' }}</h2>
          <el-button size="small" @click="showNickDialog = true">修改昵称</el-button>
        </div>

        <div class="tag-row">
          <el-tag :type="(userStore.userInfo && userStore.userInfo.role === 'admin') ? 'success' : 'info'" effect="plain">
            {{ (userStore.userInfo && userStore.userInfo.role === 'admin') ? '管理员' : '普通用户' }}
          </el-tag>
          <el-tag v-if="userStore.userInfo && userStore.userInfo.is_trial" type="warning" effect="plain">体验账号</el-tag>
        </div>

        <div class="trial-info" v-if="userStore.userInfo && userStore.userInfo.is_trial && userStore.userInfo.expire_at">
          <div class="ti-item" v-if="!isExpired">
            <span class="ti-label">剩余时间</span>
            <span class="ti-val ti-green">{{ formatRemaining() }}</span>
          </div>
          <div class="ti-item">
            <span class="ti-label">到期时间</span>
            <span class="ti-val ti-orange">{{ formatExpire(userStore.userInfo.expire_at) }}</span>
          </div>
        </div>

        <div class="pwd-btn-wrap">
          <el-button type="warning" plain @click="showPwdDialog = true">修改密码</el-button>
        </div>
      </div>
    </div>

    <!-- ========== 分割线 ========== -->
    <el-divider />

    <!-- ========== 体验账号管理（管理员） ========== -->
    <section class="trial-section" v-if="isAdmin">
      <div class="trial-bg"></div>
      <div class="trial-content">
      <div class="sec-header">
        <h3><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="vertical-align:-3px;margin-right:4px"><path d="M17 21V19C17 16.79 15.21 15 13 15H5C2.79 15 1 16.79 1 19V21"/><path d="M9 11C11.21 11 13 9.21 13 7C13 4.79 11.21 3 9 3C6.79 3 5 4.79 5 7C5 9.21 6.79 11 9 11Z"/><path d="M23 21V19C22.99 17.14 21.72 15.52 20 15.06"/></svg> 体验账号管理</h3>
        <div class="sec-header-right">
          <el-tag size="small" type="info">{{ trialTotal }} 个</el-tag>
          <el-button type="primary" size="small" @click="showCreateDialog = true">+ 新建</el-button>
        </div>
      </div>

      <div class="sec-toolbar">
        <el-input v-model="searchKeyword" placeholder="搜索用户名..." clearable style="width:240px" @clear="fetchTrialUsers" @keyup.enter="fetchTrialUsers">
          <template #prefix><el-icon><Search /></el-icon></template>
        </el-input>
      </div>

      <el-table :data="trialUsers" v-loading="trialLoading" stripe empty-text="暂无数据">
        <el-table-column prop="username" label="用户名" width="120">
          <template #default="{ row }"><strong>{{ row.username }}</strong></template>
        </el-table-column>
        <el-table-column label="密码" width="150">
          <template #default="{ row }">
            <div class="pwd-cell">
              <span :class="pwdVisibleMap[row.id] ? 'pwd-show' : 'pwd-hide'">
                <template v-if="pwdVisibleMap[row.id]">
                  {{ row.password_raw || '（未记录）' }}
                </template>
                <template v-else>******</template>
              </span>
              <el-icon class="pwd-eye" @click.stop="togglePwdVisibility(row.id)"><View v-if="!pwdVisibleMap[row.id]" /><Hide v-else /></el-icon>
            </div>
          </template>
        </el-table-column>
        <el-table-column label="状态" width="100" align="center">
          <template #default="{ row }">
            <el-tag v-if="calcRemaining(row.expire_at) <= 0" type="danger" size="small" effect="light">已过期</el-tag>
            <el-tag v-else-if="calcRemaining(row.expire_at) < 3600000" type="warning" size="small" effect="light">即将到期</el-tag>
            <el-tag v-else type="success" size="small" effect="light">正常</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="剩余" width="110" align="center">
          <template #default="{ row }">
            <span :class="calcRemaining(row.expire_at) <= 0 ? 'text-danger' : calcRemaining(row.expire_at) < 3600000 ? 'text-warning' : 'text-success'" style="font-weight:600;font-size:12px">
              {{ formatCountdown(calcRemaining(row.expire_at)) }}
            </span>
          </template>
        </el-table-column>
        <el-table-column label="过期时间" min-width="170">
          <template #default="{ row }">{{ row.expire_at ? formatDateFull(row.expire_at) : '-' }}</template>
        </el-table-column>
        <el-table-column prop="created_by_name" label="创建者" width="100" />
        <el-table-column label="操作" width="140" fixed="right" align="center">
          <template #default="{ row }">
            <el-button link type="primary" size="small" @click="openExtendDialog(row)">续期</el-button>
            <el-popconfirm title="确定删除？" @confirm="deleteTrialUser(row.id)">
              <template #reference><el-button link type="danger" size="small">删除</el-button></template>
            </el-popconfirm>
          </template>
        </el-table-column>
      </el-table>

      <div class="sec-footer" v-if="trialTotal > pageSize">
        <el-pagination v-model:current-page="currentPage" :page-size="pageSize" :total="trialTotal" layout="prev, pager, next" small background @current-change="fetchTrialUsers" />
      </div>
      </div>
    </section>

    <!-- ===== 弹窗：修改昵称 ===== -->
    <el-dialog v-model="showNickDialog" title="修改昵称" width="400px" destroy-on-close>
      <el-form label-width="85px">
        <el-form-item label="当前昵称">
          <el-input :model-value="userStore.userInfo && userStore.userInfo.username ? userStore.userInfo.username : ''" disabled />
        </el-form-item>
        <el-form-item label="新昵称">
          <el-input v-model="nickForm.username" placeholder="3-50个字符" maxlength="50" show-word-limit />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showNickDialog = false">取消</el-button>
        <el-button type="primary" @click="handleUpdateNick" :loading="nickSaving">确认</el-button>
      </template>
    </el-dialog>

    <!-- ===== 弹窗：修改密码 ===== -->
    <el-dialog v-model="showPwdDialog" title="修改密码" width="420px" destroy-on-close>
      <el-form label-width="90px">
        <el-form-item label="当前密码"><el-input v-model="pwdForm.old_password" type="password" show-password /></el-form-item>
        <el-form-item label="新密码"><el-input v-model="pwdForm.new_password" type="password" show-password placeholder="至少6位" /></el-form-item>
        <el-form-item label="确认密码"><el-input v-model="pwdForm.confirm_password" type="password" show-password @keyup.enter="handleChangePwd" /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showPwdDialog = false">取消</el-button>
        <el-button type="warning" @click="handleChangePwd" :loading="pwdSaving">确认修改</el-button>
      </template>
    </el-dialog>

    <!-- ===== 弹窗：创建体验账号 ===== -->
    <el-dialog v-model="showCreateDialog" title="创建体验账号" width="460px" destroy-on-close>
      <el-form :model="createForm" label-width="95px" :rules="createRules" ref="createFormRef">
        <el-form-item label="用户名" prop="username"><el-input v-model="createForm.username" placeholder="3-50字符" /></el-form-item>
        <el-form-item label="密码" prop="password"><el-input v-model="createForm.password" type="password" show-password placeholder="至少6位" /></el-form-item>
        <el-form-item label="体验时长" prop="trial_hours">
          <el-select v-model="createForm.trial_hours" style="width:100%">
            <el-option value="0.0167" label="1分钟（测试）" />
            <el-option value="0.0833" label="5分钟（测试）" />
            <el-option value="0.25" label="15分钟（测试）" />
            <el-option value="0.5" label="30分钟（测试）" />
            <el-option value="1" label="1小时" /><el-option value="6" label="6小时" />
            <el-option value="24" label="1天" /><el-option value="72" label="3天" />
            <el-option value="168" label="7天" /><el-option value="720" label="30天" />
          </el-select>
        </el-form-item>
        <el-form-item label="备注"><el-input v-model="createForm.remark" type="textarea" :rows="2" maxlength="200" show-word-limit /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showCreateDialog = false">取消</el-button>
        <el-button type="primary" @click="createTrialUser" :loading="creating">创建</el-button>
      </template>
    </el-dialog>

    <!-- ===== 弹窗：续期 ===== -->
    <el-dialog v-model="showExtendDialog" title="延长体验时间" width="400px" destroy-on-close>
      <p style="margin-bottom:12px">用户：<strong>{{ extendTarget && extendTarget.username ? extendTarget.username : '-' }}</strong></p>
      <p style="margin-bottom:12px;color:#606266;font-size:13px">过期时间：<strong>{{ extendTarget && extendTarget.expire_at ? formatDateFull(extendTarget.expire_at) : '-' }}</strong></p>
      <el-form label-width="80px">
        <el-form-item label="延长时间">
          <el-select v-model="extendHours" style="width:100%">
            <el-option value="0.5" label="30分钟" /><el-option value="1" label="1小时" />
            <el-option value="6" label="6小时" /><el-option value="24" label="1天" />
            <el-option value="72" label="3天" /><el-option value="168" label="7天" />
            <el-option value="720" label="30天" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showExtendDialog = false">取消</el-button>
        <el-button type="primary" @click="extendTrialUser" :loading="extending">确认延期</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import api from '@/api'
import { ElMessage } from 'element-plus'
import { View, Hide, Search } from '@element-plus/icons-vue'

const router = useRouter()
const userStore = useUserStore()
const fileInput = ref<HTMLInputElement | null>(null)
const isAdmin = computed(() => userStore.userInfo && userStore.userInfo.role === 'admin')

const nickForm = ref({ username: '' })
const pwdForm = ref({ old_password: '', new_password: '', confirm_password: '' })
const nickSaving = ref(false)
const pwdSaving = ref(false)
const showNickDialog = ref(false)
const showPwdDialog = ref(false)

const pwdVisibleMap = ref<Record<number, boolean>>({})
const pwdAutoHideTimers = ref<Record<number, ReturnType<typeof setTimeout>>>({})

let remainTimer: ReturnType<typeof setInterval> | null = null
let trialRefreshTimer: ReturnType<typeof setInterval> | null = null

// 头像
const avatarUrl = computed(() => {
  const a = userStore.userInfo && userStore.userInfo.avatar ? userStore.userInfo.avatar : null
  if (!a) return ''
  return a.startsWith('http') ? a : a
})
function triggerUpload() { if (fileInput.value) fileInput.value.click() }

async function handleAvatarChange(e: Event) {
  const input = e.target as HTMLInputElement
  const files = input.files ? input.files : []
  const file = files[0]
  if (!file) return
  const ext = file.name.split('.').pop()
  const lowerExt = ext ? ext.toLowerCase() : ''
  if (!['.jpg','.jpeg','.png','.gif','.webp'].includes('.' + lowerExt)) {
    ElMessage.error('仅支持 jpg/png/gif/webp'); return
  }
  if (file.size > 2 * 1024 * 1024) { ElMessage.error('最大 2MB'); return }
  try {
    const fd = new FormData(); fd.append('file', file)
    const res = await api.post('/auth/avatar', fd, { headers: { 'Content-Type': 'multipart/form-data' } })
    ElMessage.success(res.data.message || '上传成功')
    userStore.userInfo.avatar = res.data.avatar_url
  } catch (e: any) {
    const response = e.response
    const data = response && response.data ? response.data : null
    const detail = data && data.detail ? data.detail : null
    ElMessage.error(detail || '上传失败')
  } finally { input.value = '' }
}

async function handleDeleteAvatar() {
  try { await api.delete('/auth/avatar'); ElMessage.success('已删除'); userStore.userInfo.avatar = null }
  catch (e: any) {
    const response = e.response
    const data = response && response.data ? response.data : null
    const detail = data && data.detail ? data.detail : null
    ElMessage.error(detail || '失败')
  }
}

function togglePwdVisibility(id: number) {
  const show = !pwdVisibleMap.value[id]
  pwdVisibleMap.value[id] = show
  if (pwdAutoHideTimers.value[id]) {
    clearTimeout(pwdAutoHideTimers.value[id])
    delete pwdAutoHideTimers.value[id]
  }
  if (show) {
    pwdAutoHideTimers.value[id] = setTimeout(() => {
      pwdVisibleMap.value[id] = false
      delete pwdAutoHideTimers.value[id]
    }, 3000)
  }
}

// 昵称 & 密码
const isExpired = computed(() => {
  const isTrial = userStore.userInfo && userStore.userInfo.is_trial
  const expireAt = userStore.userInfo && userStore.userInfo.expire_at ? userStore.userInfo.expire_at : null
  return !!(isTrial && expireAt && new Date(expireAt).getTime() <= Date.now())
})

function formatExpire(s: string): string {
  const d = new Date(s), p = (n: number) => String(n).padStart(2,'0')
  return `${d.getFullYear()}-${p(d.getMonth()+1)}-${p(d.getDate())} ${p(d.getHours())}:${p(d.getMinutes())}`
}
function formatRemaining(): string {
  const expireAt = userStore.userInfo && userStore.userInfo.expire_at ? userStore.userInfo.expire_at : null
  if (!expireAt) return '-'
  const diff = new Date(expireAt).getTime() - Date.now()
  if (diff <= 0) return '已过期'
  const d = Math.floor(diff/86400000), h = Math.floor((diff%86400000)/3600000), m = Math.floor((diff%3600000)/60000), s = Math.floor((diff%60000)/1000)
  if (d > 0) return `${d}天 ${h}时${m}分`
  if (h > 0) return `${h}时 ${m}分${s}秒`
  return `${m}分 ${s}秒`
}

async function handleUpdateNick() {
  const username = nickForm.value.username ? nickForm.value.username.trim() : ''
  if (!username || username.length < 3) { ElMessage.warning('至少 3 字符'); return }
  nickSaving.value = true
  try {
    await api.put('/auth/profile', { username })
    ElMessage.success('修改成功')
    userStore.userInfo.username = username
    nickForm.value.username = ''; showNickDialog.value = false
  } catch (e: any) {
    const response = e.response
    const data = response && response.data ? response.data : null
    const detail = data && data.detail ? data.detail : null
    ElMessage.error(detail || '失败')
  } finally { nickSaving.value = false }
}

async function handleChangePwd() {
  if (!pwdForm.value.old_password || !pwdForm.value.new_password) { ElMessage.warning('请填写完整'); return }
  if (pwdForm.value.new_password.length < 6) { ElMessage.warning('至少6位'); return }
  if (pwdForm.value.new_password !== pwdForm.value.confirm_password) { ElMessage.warning('两次不一致'); return }
  pwdSaving.value = true
  try {
    await api.put('/auth/change-password', { old_password: pwdForm.value.old_password, new_password: pwdForm.value.new_password })
    ElMessage.success('修改成功，请重新登录')
    pwdForm.value = { old_password: '', new_password: '', confirm_password: '' }; showPwdDialog.value = false
    setTimeout(() => { userStore.logout(); router.push('/login') }, 1500)
  } catch (e: any) {
    const response = e.response
    const data = response && response.data ? response.data : null
    const detail = data && data.detail ? data.detail : null
    ElMessage.error(detail || '失败')
  } finally { pwdSaving.value = false }
}

// 体验账号管理
const trialUsers = ref<any[]>([])
const trialTotal = ref(0)
const trialLoading = ref(false)
const searchKeyword = ref('')
const currentPage = ref(1)
const pageSize = 20
const showCreateDialog = ref(false)
const creating = ref(false)
const createFormRef = ref()
const createForm = reactive({ username: '', password: '', trial_hours: '0.0167', remark: '' })
const createRules = {
  username: [{ required: true, message: '请输入', trigger: 'blur' }, { min: 3, max: 50, message: '3-50字符', trigger: 'blur' }],
  password: [{ required: true, message: '请输入', trigger: 'blur' }, { min: 6, message: '至少6位', trigger: 'blur' }],
  trial_hours: [{ required: true, message: '请选择', trigger: 'change' }]
}
const showExtendDialog = ref(false)
const extending = ref(false)
const extendTarget = ref<any>(null)
const extendHours = ref('1')

function calcRemaining(exp: string | null): number { return exp ? new Date(exp).getTime() - Date.now() : 0 }
function formatCountdown(ms: number): string {
  if (ms <= 0) return '已过期'
  const s = Math.max(0, Math.floor(ms / 1000))
  const d = Math.floor(s / 86400), h = Math.floor((s % 86400) / 3600), m = Math.floor((s % 3600) / 60), sec = s % 60
  if (d > 0) return d + '天' + (h ? h + '时' : '')
  if (h > 0) return h + '时' + m + '分'
  return m + '分' + sec + '秒'
}
function formatDateFull(ds: string): string {
  const d = new Date(ds), p = (n: number) => String(n).padStart(2, '0')
  return `${d.getFullYear()}-${p(d.getMonth()+1)}-${p(d.getDate())} ${p(d.getHours())}:${p(d.getMinutes())}:${p(d.getSeconds())}`
}

async function fetchTrialUsers() {
  if (!isAdmin.value) return
  trialLoading.value = true
  try {
    const params: any = { page: currentPage.value, page_size: pageSize }
    if (searchKeyword.value.trim()) params.keyword = searchKeyword.value.trim()
    const res = await api.get('/auth/trial-users', { params })
    trialUsers.value = res.data.items || []; trialTotal.value = res.data.total || 0
  } catch (e) {} finally { trialLoading.value = false }
}

async function createTrialUser() {
  if (!createFormRef.value) return
  try { await createFormRef.value.validate() } catch { return }
  creating.value = true
  try {
    await api.post('/auth/trial-users', { ...createForm, trial_hours: Number(createForm.trial_hours) })
    ElMessage.success('创建成功')
    showCreateDialog.value = false; createForm.username = ''; createForm.password = ''; createForm.remark = ''; createForm.trial_hours = '0.0167'; fetchTrialUsers()
  } catch (e: any) {
    const response = e.response
    const data = response && response.data ? response.data : null
    const detail = data && data.detail ? data.detail : null
    ElMessage.error(detail || '失败')
  } finally { creating.value = false }
}

async function deleteTrialUser(id: number) {
  try { await api.delete('/auth/trial-users/' + id); ElMessage.success('已删除'); fetchTrialUsers() }
  catch (e: any) {
    const response = e.response
    const data = response && response.data ? response.data : null
    const detail = data && data.detail ? data.detail : null
    ElMessage.error(detail || '失败')
  }
}

function openExtendDialog(row: any) { extendTarget.value = row; extendHours.value = '1'; showExtendDialog.value = true }

async function extendTrialUser() {
  if (!extendTarget.value) return
  extending.value = true
  try {
    const res = await api.put(`/auth/trial-users/${extendTarget.value.id}/extend?extra_hours=${Number(extendHours.value)}`)
    const message = res.data && res.data.message ? res.data.message : '操作成功'
    ElMessage.success(message); showExtendDialog.value = false; fetchTrialUsers()
  } catch (e: any) {
    const response = e.response
    const data = response && response.data ? response.data : null
    const detail = data && data.detail ? data.detail : null
    ElMessage.error(detail || '失败')
  } finally { extending.value = false }
}

onMounted(() => {
  remainTimer = setInterval(() => {}, 1000)
  if (isAdmin.value) { fetchTrialUsers(); trialRefreshTimer = setInterval(fetchTrialUsers, 30000) }
})

onUnmounted(() => {
  if (remainTimer) clearInterval(remainTimer)
  if (trialRefreshTimer) clearInterval(trialRefreshTimer)
  Object.values(pwdAutoHideTimers.value).forEach(t => clearTimeout(t))
})
</script>

<style scoped>
.account-page { }

.profile-section {
  position: relative;
  display: flex;
  align-items: center;
  gap: 32px;
  padding: 32px 28px;
  border-radius: 16px;
  background: linear-gradient(135deg, #ffffff 0%, #fafcff 100%);
  border: 1px solid rgba(22, 119, 255, 0.12);
  box-shadow: 0 4px 16px rgba(0, 82, 217, 0.08);
  overflow: hidden;
  transition: all 0.25s ease;
}

.profile-section:hover {
  box-shadow: 0 6px 24px rgba(0, 82, 217, 0.12);
  border-color: rgba(22, 119, 255, 0.2);
}

/* 动态背景层 */
.profile-bg {
  position: absolute; inset: 0; z-index: 0;
  pointer-events: none;
}

/* 极光效果 */
.aurora {
  position: absolute;
  width: 200%; height: 200%;
  top: -50%; left: -50%;
  background: conic-gradient(
    from 180deg at 50% 50%,
    rgba(103, 194, 58, .14) 0deg,
    rgba(64, 158, 255, .16) 90deg,
    rgba(230, 162, 60, .12) 180deg,
    rgba(144, 100, 220, .13) 270deg,
    rgba(103, 194, 58, .14) 360deg
  );
  animation: aurora-spin 12s linear infinite;
  filter: blur(30px);
}
@keyframes aurora-spin {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}

/* 浮动光球 */
.orb {
  position: absolute;
  border-radius: 50%;
  filter: blur(2px);
  opacity: .7;
}
.orb-1 {
  width: 160px; height: 160px;
  top: -30px; right: 5%;
  background: radial-gradient(circle, rgba(64, 158, 255, .38), transparent 70%);
  animation: orb-float-1 6s ease-in-out infinite;
}
.orb-2 {
  width: 120px; height: 120px;
  bottom: -20px; left: 8%;
  background: radial-gradient(circle, rgba(103, 194, 58, .32), transparent 70%);
  animation: orb-float-2 7s ease-in-out infinite;
}
.orb-3 {
  width: 100px; height: 100px;
  top: 35%; right: 18%;
  background: radial-gradient(circle, rgba(230, 162, 60, .28), transparent 70%);
  animation: orb-float-3 5s ease-in-out infinite;
}

@keyframes orb-float-1 {
  0%, 100% { transform: translate(0, 0) scale(1); }
  33% { transform: translate(-10px, 15px) scale(1.08); }
  66% { transform: translate(8px, -8px) scale(.95); }
}
@keyframes orb-float-2 {
  0%, 100% { transform: translate(0, 0) scale(1); }
  33% { transform: translate(12px, -10px) scale(1.1); }
  66% { transform: translate(-6px, 8px) scale(.92); }
}
@keyframes orb-float-3 {
  0%, 100% { transform: translate(0, 0) scale(1); }
  50% { transform: translate(-14px, 12px) scale(1.12); }
}

/* 内容层 - 确保在背景之上 */
.profile-section > .avatar-box,
.profile-section > .info-box {
  position: relative; z-index: 1;
}

.avatar-box {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
  flex-shrink: 0;
}
.avatar-wrapper {
  position: relative;
  cursor: pointer;
  border-radius: 50%;
  overflow: hidden;
  transition: transform .2s;
}
.avatar-wrapper:hover { transform: scale(1.06); }
.avatar-wrapper:hover .avatar-mask { opacity: 1; }
.avatar-mask {
  position: absolute; inset: 0;
  background: rgba(0,0,0,.4);
  display: flex; align-items: center; justify-content: center;
  opacity: 0; transition: opacity .2s;
  border-radius: 50%;
}
.avatar-mask span { font-size: 22px; }
.avatar-tip { font-size: 11px; color: #a0aab8; }

.info-box { flex: 1; min-width: 0; display: flex; flex-direction: column; gap: 8px; }

.name-row {
  display: flex; align-items: center; gap: 12px;
}
.name-row h2 {
  margin: 0; font-size: 24px; color: #1a1a2e; letter-spacing: .5px;
}

.tag-row { display: flex; gap: 8px; flex-wrap: wrap; }

.trial-info {
  display: flex; gap: 24px; margin-top: 4px;
  padding: 10px 14px;
  background: rgba(253, 246, 236, .85);
  backdrop-filter: blur(4px);
  border-radius: 8px; border: 1px solid rgba(250, 236, 216, .9);
}
.ti-item { display: flex; flex-direction: column; gap: 2px; }
.ti-label { font-size: 11px; color: #b88230; }
.ti-val { font-size: 15px; font-weight: 700; }
.ti-green { color: #67C23A; }
.ti-orange { color: #E6A23C; }

.pwd-btn-wrap { margin-top: 8px; }

/* ===== 体验账号管理 - 背景 ===== */
.trial-section {
  position: relative;
  padding: 24px;
  border-radius: 16px;
  background: linear-gradient(135deg, #ffffff 0%, #fafcff 100%);
  border: 1px solid rgba(22, 119, 255, 0.12);
  box-shadow: 0 4px 16px rgba(0, 82, 217, 0.08);
  overflow: hidden;
  transition: all 0.25s ease;
}

.trial-section:hover {
  box-shadow: 0 6px 24px rgba(0, 82, 217, 0.12);
  border-color: rgba(22, 119, 255, 0.2);
}

.trial-bg {
  position: absolute; inset: 0;
  background: linear-gradient(135deg, rgba(240, 247, 255, 0.3) 0%, rgba(230, 242, 255, 0.2) 50%, rgba(245, 249, 255, 0.3) 100%);
  z-index: 0;
}

.trial-content {
  position: relative; z-index: 1;
}

.sec-header {
  display: flex; align-items: center; justify-content: space-between;
  margin-bottom: 16px;
  padding-bottom: 16px;
  border-bottom: 1px solid rgba(22, 119, 255, 0.08);
}
.sec-header h3 {
  margin: 0; font-size: 17px; font-weight: 700; display: flex; align-items: center; gap: 8px; color: var(--text-primary);
}
.sec-header-right { display: flex; align-items: center; gap: 10px; }

.sec-toolbar { margin-bottom: 12px; }

.sec-footer { margin-top: 16px; display: flex; justify-content: flex-end; }

.text-danger { color: #F56C6C; }
.text-warning { color: #E6A23C; }
.text-success { color: #67C23A; }

.pwd-cell {
  display: flex; align-items: center; gap: 6px;
}
.pwd-hide { letter-spacing: 2px; color: #606266; font-family: Consolas, monospace; font-size: 13px; }
.pwd-show { color: #303133; font-family: Consolas, monospace; font-size: 12px; word-break: break-all; }
.pwd-eye { cursor: pointer; color: #909399; font-size: 15px; transition: color .2s; display: flex; align-items: center; }
.pwd-eye:hover { color: #409EFF; }
</style>
