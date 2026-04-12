<template>
  <div class="templates-page page-wrapper">
    <el-row :gutter="12">
      <el-col :span="8">
        <el-card shadow="never" style="height: calc(100vh - 150px); display: flex; flex-direction: column;" class="content-card">
          <template #header>
            <div style="display: flex; justify-content: space-between; align-items: center;">
              <span>✏️ 提示词模板</span>
              <el-button type="primary" size="small" @click="createTemplate">+ 新建模板</el-button>
            </div>
          </template>

          <div class="template-list" v-loading="loading">
            <div
              v-for="tpl in templates"
              :key="tpl.id"
              class="template-item"
              :class="{ active: selectedId === tpl.id }"
              @click="selectTemplate(tpl)"
            >
              <div class="tpl-header">
                <span class="tpl-name">{{ tpl.name }}</span>
                <el-tag v-if="tpl.is_default" size="small" type="success">默认</el-tag>
                <el-tag v-if="tpl.is_system" size="small" type="info">系统</el-tag>
              </div>
              <p class="tpl-desc">{{ tpl.description || '自定义AI提示词' }}</p>
              <div class="tpl-meta">
                <span>使用 {{ tpl.use_count }} 次</span>
                <el-space>
                  <el-button text size="small" @click.stop="setAsDefault(tpl)" :disabled="tpl.is_default">设为默认</el-button>
                  <el-popconfirm title="确定删除？" @confirm.stop="deleteTemplate(tpl)">
                    <template #reference>
                      <el-button text size="small" type="danger" @click.stop :disabled="tpl.is_system">删除</el-button>
                    </template>
                  </el-popconfirm>
                </el-space>
              </div>
            </div>

            <el-empty v-if="templates.length === 0" description="暂无模板，点击右上角创建" />
          </div>
        </el-card>
      </el-col>

      <el-col :span="16">
        <el-card shadow="never" v-if="selectedId || isCreating" style="height: calc(100vh - 150px);" class="content-card">
          <template #header>
            <div style="display: flex; justify-content: space-between; align-items: center;">
              <span>{{ isCreating ? '新建模板' : '编辑模板' }}</span>
              <el-space>
                <el-button size="small" @click="previewTemplate">预览效果</el-button>
                <el-button type="primary" size="small" @click="saveTemplate">保存模板</el-button>
              </el-space>
            </div>
          </template>

          <el-form label-width="80px">
            <el-form-item label="模板名称">
              <el-input v-model="editForm.name" placeholder="给模板起个名字" />
            </el-form-item>
            <el-form-item label="描述">
              <el-input v-model="editForm.description" placeholder="简短描述此模板的用途" />
            </el-form-item>
            <el-form-item label="模板内容">
              <div class="editor-toolbar">
                <span>{{ toolbarHint }}</span>
                <el-button size="small" text @click="insertVariable('brand')">插入品牌变量</el-button>
                <el-button size="small" text @click="insertVariable('style_options')">插入风格变量</el-button>
                <el-button size="small" text @click="insertVariable('duration_min')">插入时长变量</el-button>
              </div>
              <el-input
                v-model="editForm.template_content"
                type="textarea"
                :rows="20"
                placeholder="在此编写你的专属AI提示词..."
                style="font-family: Consolas, Monaco, monospace; font-size: 13px;"
              />
            </el-form-item>
            <el-form-item label="检测到的变量">
              <div class="detected-vars">
                <el-tag
                  v-for="v in detectedVariables"
                  :key="v.name"
                  closable
                  @close="removeVariable(v.name)"
                  size="small"
                  style="margin: 2px;"
                >
                  {{ varLabel(v.name) }}
                  <span style="color: #909399; font-size: 11px;">({{ v.label }})</span>
                </el-tag>
                <span v-if="detectedVariables.length === 0" style="color: #c0c4cc;">{{ emptyHint }}</span>
              </div>
            </el-form-item>
          </el-form>
        </el-card>

        <el-card v-else style="height: calc(100vh - 150px); display: flex; align-items: center; justify-content: center;" class="content-card">
          <el-empty description="选择左侧模板进行编辑，或新建一个模板">
            <el-button type="primary" @click="createTemplate">+ 创建我的第一个模板</el-button>
          </el-empty>
        </el-card>
      </el-col>
    </el-row>

    <el-dialog v-model="previewVisible" title="模板渲染预览" width="700px" top="5vh">
      <div class="preview-variables">
        <h5>填写变量值：</h5>
        <el-form :inline="true" label-width="100px">
          <el-form-item
            v-for="v in detectedVariables"
            :key="v.name"
            :label="v.label || v.name"
          >
            <el-input
              v-model="previewVars[v.name]"
              :placeholder="'输入' + v.label"
              style="width: 200px"
            />
          </el-form-item>
        </el-form>
      </div>
      <el-divider>渲染结果</el-divider>
      <div class="preview-result markdown-body" v-html="renderedPreview"></div>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted } from 'vue'
import api from '@/api'
import { ElMessage } from 'element-plus'
import MarkdownIt from 'markdown-it'

const md = new MarkdownIt()
const toolbarHint = "使用 {{变量名}} 定义变量占位符"
const emptyHint = "未检测到变量，请在内容中使用 {{变量名}} 格式定义"

function varLabel(name: string): string {
  return '{' + '{' + name + '}' + '}'
}

const loading = ref(false)
const templates = ref<any[]>([])
const selectedId = ref<number | null>(null)
const isCreating = ref(false)
const previewVisible = ref(false)

const editForm = reactive({
  name: '',
  description: '',
  template_content: ''
})

const previewVars = ref<Record<string, string>>({})

const detectedVariables = computed(() => {
  const matches = editForm.template_content.match(/\{\{(\w+)\}\}/g) || []
  const unique = [...new Set(matches.map(m => m.replace(/\{\{|\}\}/g, '')))]
  const defaultLabels: Record<string, string> = {
    brand: '品牌名称', brand_en: '品牌英文名',
    duration_min: '最短时长', duration_max: '最长时长',
    hook_seconds: '钩子时长', word_count_min: '最少字数',
    word_count_max: '最多字数', style_options: '风格选项',
    example_models: '示例车型', mid1_end: '中段1结束',
    mid2_end: '中段2结束', mid3_end: '中段3结束'
  }
  return unique.map(name => ({
    name,
    label: defaultLabels[name] || name
  }))
})

const renderedPreview = computed(() => {
  let content = editForm.template_content
  for (const [key, value] of Object.entries(previewVars.value)) {
    content = content.replaceAll('{{' + key + '}}', value)
  }
  return md.render(content)
})

onMounted(() => fetchTemplates())

async function fetchTemplates() {
  loading.value = true
  try {
    const res = await api.get('/templates')
    templates.value = res.data
  } finally {
    loading.value = false
  }
}

function selectTemplate(tpl: any) {
  selectedId.value = tpl.id
  isCreating.value = false
  editForm.name = tpl.name
  editForm.description = tpl.description || ''
  editForm.template_content = tpl.template_content
}

function createTemplate() {
  selectedId.value = null
  isCreating.value = true
  editForm.name = ''
  editForm.description = ''
  editForm.template_content = `# Role

你是一位专业的汽车短视频编导，擅长创作高转化口播脚本。

# Task

根据用户提供的【主题词】，撰写包含【拍摄画面】+【口播台词】的短视频脚本。

# Constraints

1. 时长控制在15-30秒内。
2. 开头必须有强力钩子。
3. 拒绝书面语，必须口语化。
4. 场景以4S店内为主。

# Output Format

| 场景 | 运镜 | 画面 | 台词 |
|---|---|---|---|
| 开头 | ... | ... | [钩子] |
| 中段 | ... | ... | [核心卖点] |
| 结尾 | ... | ... | [留资引导] |

`
}

async function saveTemplate() {
  if (!editForm.name.trim()) {
    ElMessage.warning('请输入模板名称')
    return
  }
  if (!editForm.template_content.trim()) {
    ElMessage.warning('请输入模板内容')
    return
  }

  try {
    if (isCreating.value || !selectedId.value) {
      const res = await api.post('/templates', {
        name: editForm.name,
        description: editForm.description,
        template_content: editForm.template_content
      })
      selectedId.value = res.data.id
      isCreating.value = false
      ElMessage.success('模板创建成功')
    } else {
      await api.put('/templates/' + selectedId.value, {
        name: editForm.name,
        description: editForm.description,
        template_content: editForm.template_content
      })
      ElMessage.success('保存成功')
    }
    fetchTemplates()
  } catch (e) { /* handled by interceptor */ }
}

async function deleteTemplate(tpl: any) {
  if (tpl.is_system) {
    ElMessage.warning('系统内置模板不能删除')
    return
  }
  await api.delete('/templates/' + tpl.id)
  ElMessage.success('已删除')
  if (selectedId.value === tpl.id) {
    selectedId.value = null
  }
  fetchTemplates()
}

async function setAsDefault(tpl: any) {
  await api.post('/templates/' + tpl.id + '/set-default')
  ElMessage.success('已将「' + tpl.name + '」设为默认')
  fetchTemplates()
}

function previewTemplate() {
  previewVars.value = {}
  detectedVariables.value.forEach(v => {
    previewVars.value[v.name] = ''
  })
  previewVisible.value = true
}

function insertVariable(varName: string) {
  const textarea = document.querySelector('.el-textarea__inner') as HTMLTextAreaElement
  if (!textarea) return
  const start = textarea.selectionStart
  const end = textarea.selectionEnd
  const text = editForm.template_content
  const insertStr = '{{' + varName + '}}'
  editForm.template_content = text.slice(0, start) + insertStr + text.slice(end)
  setTimeout(() => {
    textarea.focus()
    textarea.setSelectionRange(start + insertStr.length, start + insertStr.length)
  }, 50)
}
</script>

<style scoped>
.content-card {
  border-radius: 12px;
  border: 1px solid rgba(22,119,255,0.12);
  box-shadow: 0 2px 8px rgba(0,82,217,0.04);
}
.content-card :deep(.el-card__header) {
  padding: 12px 18px;
  border-bottom: 1px solid rgba(22,119,255,0.08);
  font-weight: 700;
  color: var(--text-primary);
}
.content-card :deep(.el-card__body) {
  padding: 14px 18px;
}

.template-list {
  flex: 1; overflow-y: auto;
}
.template-item {
  padding: 12px; border: 1px solid rgba(22,119,255,0.12);
  border-radius: 10px; margin-bottom: 8px;
  background: linear-gradient(135deg, #ffffff 0%, #fafcff 100%);
  cursor: pointer; transition: all 0.25s ease;
}
.template-item:hover { border-color: rgba(22,119,255,0.2); box-shadow: 0 4px 16px rgba(0,82,217,0.08); }
.template-item.active { border-color: var(--primary); background: rgba(240,247,255,0.5); box-shadow: 0 4px 16px rgba(0,82,217,0.1); }
.tpl-header { display: flex; align-items: center; gap: 6px; margin-bottom: 4px; }
.tpl-name { font-weight: 700; font-size: 13px; color: var(--text-primary); }
.tpl-desc { font-size: 11px; color: var(--text-secondary); margin-bottom: 6px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.tpl-meta { display: flex; justify-content: space-between; align-items: center; font-size: 11px; color: var(--text-muted); }

.editor-toolbar {
  display: flex; align-items: center; gap: 6px;
  padding: 8px 12px; background: rgba(240,247,255,0.5); border-radius: 6px;
  margin-bottom: 6px; font-size: 11px; color: var(--text-secondary);
  border: 1px solid rgba(22,119,255,0.06);
}
.detected-vars { min-height: 24px; }
.preview-variables h5 { margin-bottom: 10px; color: var(--text-regular); font-size: 13px; }
.preview-result {
  max-height: 350px; overflow-y: auto;
  padding: 12px; background: rgba(240,247,255,0.3); border-radius: 8px;
  line-height: 1.6; font-size: 13px; border: 1px solid rgba(22,119,255,0.06);
}
</style>
