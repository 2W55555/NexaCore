<template>
  <div class="script-detail-page" v-loading="loading">
    <el-card shadow="hover">
      <template #header>
        <div style="display: flex; justify-content: space-between; align-items: center;">
          <div>
            <el-button text @click="$router.push('/scripts')">← 返回列表</el-button>
            <span style="margin-left: 12px;">脚本详情 #{{ script?.id }}</span>
          </div>
          <el-space>
            <el-button type="primary" @click="handleExport">导出Excel</el-button>
            <el-button :type="script?.is_favorited ? 'warning' : ''" @click="toggleFavorite">
                {{ script?.is_favorited ? '取消收藏' : '收藏' }}
              </el-button>
          </el-space>
        </div>
      </template>

      <div v-if="script" class="detail-content">
        <!-- 元信息 -->
        <el-descriptions :column="3" border size="small" class="meta-info">
          <el-descriptions-item label="车型">{{ script.model?.model_name }}</el-descriptions-item>
          <el-descriptions-item label="风格">
            <el-tag>{{ script.style_type }}</el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="主题">{{ script.topic || '-' }}</el-descriptions-item>
          <el-descriptions-item label="AI模型">{{ script.ai_provider }} / {{ script.ai_model }}</el-descriptions-item>
          <el-descriptions-item label="生成耗时">{{ (script.generation_duration || 0) / 1000 }}s</el-descriptions-item>
          <el-descriptions-item label="相似度">
            <el-tag :type="(Number(script.similarity_score) || 0) > 0.7 ? 'danger' : 'success'" size="small">
              {{ ((Number(script.similarity_score) || 0) * 100).toFixed(1) }}%
            </el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="生成时间">{{ formatTime(script.created_at) }}</el-descriptions-item>
          <el-descriptions-item label="导出次数">{{ script.export_count }}</el-descriptions-item>
          <el-descriptions-item label="模板">{{ script.template?.name || '默认模板' }}</el-descriptions-item>
        </el-descriptions>

        <!-- 脚本内容 -->
        <div class="content-section">
          <h4>脚本内容</h4>
          <div v-if="editing" class="edit-area">
            <el-input
              v-model="editContent"
              type="textarea"
              :rows="20"
              style="font-family: monospace;"
            />
            <div style="margin-top: 12px; display: flex; gap: 10px;">
              <el-button type="primary" size="small" @click="handleSaveEdit">保存修改</el-button>
              <el-button size="small" @click="cancelEdit">取消</el-button>
            </div>
          </div>
          <div v-else class="view-area markdown-body" v-html="renderedContent"></div>

          <div style="margin-top: 16px;" v-if="!editing">
            <el-button text type="primary" size="small" @click="startEdit">✏️ 编辑内容</el-button>
          </div>
        </div>
      </div>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import api from '@/api'
import { ElMessage, ElMessageBox } from 'element-plus'
import MarkdownIt from 'markdown-it'

const md = new MarkdownIt({ html: true, breaks: true })
const route = useRoute()
const router = useRouter()

const loading = ref(false)
const script = ref<any>(null)
const editing = ref(false)
const editContent = ref('')

const renderedContent = computed(() => {
  return script.value ? md.render(script.value.content) : ''
})

onMounted(() => fetchScript())

async function fetchScript() {
  loading.value = true
  try {
    const res = await api.get(`/scripts/${route.params.id}`)
    script.value = res.data
  } catch (e) {
    ElMessage.error('获取脚本失败')
    router.push('/scripts')
  } finally {
    loading.value = false
  }
}

function startEdit() {
  editContent.value = script.value.content
  editing.value = true
}

function cancelEdit() {
  editing.value = false
}

async function handleSaveEdit() {
  try {
    await api.put(`/scripts/${route.params.id}`, { content: editContent.value })
    script.value.content = editContent.value
    editing.value = false
    ElMessage.success('保存成功')
  } catch (e) {
    ElMessage.error('保存失败')
  }
}

async function toggleFavorite() {
  try {
    const res = await api.post(`/scripts/${route.params.id}/favorite`)
    script.value.is_favorited = res.data.is_favorited
  } catch (e) { /* ignore */ }
}

async function handleExport() {
  try {
    const res = await api.post('/scripts/export', [Number(route.params.id)], { responseType: 'blob' })
    const url = window.URL.createObjectURL(new Blob([res.data]))
    const link = document.createElement('a')
    link.href = url
    link.download = `脚本_${route.params.id}.xlsx`
    link.click()
    window.URL.revokeObjectURL(url)
    ElMessage.success('导出成功')
  } catch (e) {
    ElMessage.error('导出失败')
  }
}

function formatTime(timeStr: string): string {
  return timeStr ? new Date(timeStr).toLocaleString('zh-CN') : ''
}
</script>

<style scoped>
.meta-info { margin-bottom: 24px; }
.content-section h4 {
  font-size: 16px; color: #303133;
  padding-bottom: 12px; border-bottom: 2px solid #409EFF; margin-bottom: 16px;
}
.view-area {
  background: #fff; padding: 24px; border-radius: 8px;
  box-shadow: 0 1px 4px rgba(0,0,0,0.04);
  line-height: 1.8;
}
.view-area :deep(table) {
  width: 100%; border-collapse: collapse; margin: 12px 0;
}
.view-area :deep(th), .view-area :deep(td) {
  border: 1px solid #dcdfe6; padding: 8px 12px; font-size: 14px;
}
.view-area :deep(th) { background: #f5f7fa; font-weight: 600; }
</style>
