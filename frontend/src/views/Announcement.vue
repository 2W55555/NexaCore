<template>
  <div class="announcement-page page-wrapper">
    <div class="page-header">
      <h2><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="vertical-align:-3px;margin-right:6px"><path d="M18 8A6 6 0 0 0 6 8C6 14 4 16 4 16H20C20 16 18 14 18 8Z"/><path d="M10.3 20C10.6 21.1 11.2 22 12 22C12.8 22 13.4 21.1 13.7 20"/></svg>公告中心</h2>
      <el-button v-if="isAdmin" type="primary" @click="showCreateDialog = true">
        <el-icon><Plus /></el-icon> 发布公告
      </el-button>
    </div>

    <div class="ann-list" v-loading="loading">
      <div v-if="announcements.length === 0 && !loading" class="empty-state">
        <el-empty description="暂无公告" />
      </div>

      <div v-for="item in announcements" :key="item.id" class="ann-card" :class="{ pinned: item.is_pinned }">
        <div class="ann-header">
          <div class="ann-title-row">
            <span class="pin-icon" v-if="item.is_pinned"><svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#E6A23C" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 17V22M9 2H15L17 7H7L9 2Z"/><path d="M7 7H17V12C17 14.76 14.76 17 12 17C9.24 17 7 14.76 7 12V7Z"/></svg></span>
            <h3 class="ann-title">{{ item.title }}</h3>
            <el-tag :type="item.announcement_type === 'urgent' ? 'danger' : item.announcement_type === 'important' ? 'warning' : 'info'" size="small">
              {{ typeMap[item.announcement_type] || item.announcement_type }}
            </el-tag>
          </div>
          <div class="ann-meta">
            <span>{{ item.creator_name }}</span>
            <span>{{ formatTime(item.created_at) }}</span>
          </div>
        </div>
        <div class="ann-content" v-html="formatContent(item.content)"></div>
        <div class="ann-actions" v-if="isAdmin">
          <el-button text type="primary" size="small" @click="editAnn(item)">编辑</el-button>
          <el-popconfirm title="确定删除此公告？" @confirm="deleteAnn(item.id)">
            <template #reference><el-button text type="danger" size="small">删除</el-button></template>
          </el-popconfirm>
        </div>
      </div>
    </div>

    <!-- 创建/编辑对话框 -->
    <el-dialog v-model="showCreateDialog" :title="editingId ? '编辑公告' : '发布公告'" width="600px" destroy-on-close>
      <el-form :model="form" label-width="80px">
        <el-form-item label="标题" required>
          <el-input v-model="form.title" placeholder="请输入公告标题" maxlength="255" show-word-limit />
        </el-form-item>
        <el-form-item label="类型">
          <el-select v-model="form.announcement_type">
            <el-option label="普通通知" value="notice" />
            <el-option label="重要通知" value="important" />
            <el-option label="紧急通知" value="urgent" />
          </el-select>
        </el-form-item>
        <el-form-item label="置顶">
          <el-switch v-model="isPinned" active-text="是" inactive-text="否" />
        </el-form-item>
        <el-form-item label="内容" required>
          <el-input v-model="form.content" type="textarea" :rows="8" placeholder="请输入公告内容（支持Markdown）" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showCreateDialog = false">取消</el-button>
        <el-button type="primary" :loading="saving" @click="submitAnn">{{ editingId ? '保存' : '发布' }}</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'
import api from '@/api'
import { useUserStore } from '@/stores/user'

const userStore = useUserStore()
const isAdmin = computed(() => userStore.userInfo && userStore.userInfo.role === 'admin')

const loading = ref(false)
const saving = ref(false)
const announcements = ref<any[]>([])
const showCreateDialog = ref(false)
const editingId = ref<number | null>(null)
const isPinned = ref(false)
const form = ref({ title: '', content: '', announcement_type: 'notice', priority: 0, is_pinned: 0 })

const typeMap: Record<string, string> = { notice: '通知', important: '重要', urgent: '紧急' }

function formatTime(s: string) {
  const d = new Date(s)
  return `${d.getFullYear()}-${String(d.getMonth()+1).padStart(2,'0')}-${String(d.getDate()).padStart(2,'0')} ${String(d.getHours()).padStart(2,'0')}:${String(d.getMinutes()).padStart(2,'0')}`
}

function formatContent(content: string) {
  return content.replace(/\n/g, '<br>').replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
}

async function fetchAnnouncements() {
  loading.value = true
  try {
    const res = await api.get('/announcements')
    announcements.value = res.data.items
  } catch (e: any) {
    const response = e.response
    const data = response && response.data ? response.data : null
    const detail = data && data.detail ? data.detail : null
    ElMessage.error(detail || '加载失败')
  } finally { loading.value = false }
}

function editAnn(item: any) {
  editingId.value = item.id
  form.value = { title: item.title, content: item.content, announcement_type: item.announcement_type, priority: item.priority, is_pinned: item.is_pinned }
  isPinned.value = !!item.is_pinned
  showCreateDialog.value = true
}

function resetForm() {
  editingId.value = null
  form.value = { title: '', content: '', announcement_type: 'notice', priority: 0, is_pinned: 0 }
  isPinned.value = false
}

async function submitAnn() {
  if (!form.value.title.trim() || !form.value.content.trim()) { ElMessage.warning('请填写完整信息'); return }
  saving.value = true
  try {
    form.value.is_pinned = isPinned.value ? 1 : 0
    if (editingId.value) {
      await api.put(`/announcements/${editingId.value}`, form.value)
      ElMessage.success('已更新')
    } else {
      await api.post('/announcements', form.value)
      ElMessage.success('发布成功')
    }
    showCreateDialog.value = false
    resetForm()
    fetchAnnouncements()
  } catch (e: any) {
    const response = e.response
    const data = response && response.data ? response.data : null
    const detail = data && data.detail ? data.detail : null
    ElMessage.error(detail || '操作失败')
  } finally { saving.value = false }
}

async function deleteAnn(id: number) {
  try {
    await api.delete(`/announcements/${id}`)
    ElMessage.success('已删除')
    fetchAnnouncements()
  } catch (e: any) {
    const response = e.response
    const data = response && response.data ? response.data : null
    const detail = data && data.detail ? data.detail : null
    ElMessage.error(detail || '删除失败')
  }
}

onMounted(() => { fetchAnnouncements() })
</script>

<style scoped>
.announcement-page { }

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
  padding-bottom: 16px;
  border-bottom: 1px solid rgba(22, 119, 255, 0.08);
}
.page-header h2 { margin: 0; font-size: 20px; color: var(--text-primary); font-weight: 700; }

.ann-list { display: flex; flex-direction: column; gap: 14px; }

.ann-card {
  background: linear-gradient(135deg, #ffffff 0%, #fafcff 100%);
  border-radius: 14px;
  padding: 18px 22px;
  box-shadow: 0 2px 8px rgba(0, 82, 217, 0.04);
  border: 1px solid rgba(22, 119, 255, 0.12);
  border-left: 4px solid #dcdfe6;
  transition: all .25s ease;
}
.ann-card:hover { box-shadow: 0 4px 16px rgba(0, 82, 217, 0.08); border-color: rgba(22,119,255,0.2); }
.ann-card.pinned { border-left-color: #E6A23C; background: linear-gradient(135deg, #fffbf0 0%, #fff 60%); }

.ann-header { margin-bottom: 10px; }
.ann-title-row { display: flex; align-items: center; gap: 8px; }
.pin-icon { font-size: 16px; }
.ann-title { margin: 0; font-size: 16px; color: var(--text-primary); flex: 1; font-weight: 700; }
.ann-meta { display: flex; gap: 16px; font-size: 12px; color: var(--text-secondary); margin-top: 6px; }

.ann-content {
  font-size: 14px;
  line-height: 1.75;
  color: var(--text-secondary);
  padding: 12px 16px;
  background: rgba(240, 247, 255, 0.3);
  border-radius: 8px;
  margin-bottom: 10px;
  max-height: 200px;
  overflow-y: auto;
  border: 1px solid rgba(22, 119, 255, 0.06);
}

.ann-actions { display: flex; justify-content: flex-end; gap: 4px; }

.empty-state { padding: 40px 0; }
</style>
