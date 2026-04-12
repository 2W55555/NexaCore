<template>
  <div class="dashboard">
    <div class="page-header">
      <div class="header-left">
        <h2 class="page-title">工作台</h2>
        <p class="welcome-text">{{ greeting }}，{{ username }}</p>
      </div>
      <div class="header-right">
        <span class="date-info">{{ currentDate }}</span>
      </div>
    </div>

    <el-row :gutter="12" class="stat-cards">
      <el-col :xs="12" :sm="6" v-for="stat in stats" :key="stat.label">
        <div class="stat-card" :style="{ '--accent': stat.color }">
          <div class="stat-card-inner">
            <div class="stat-icon-wrap">
              <span class="stat-emoji">{{ stat.emoji }}</span>
            </div>
            <div class="stat-body">
              <div class="stat-value">
                <count-to :end-val="stat.value" :duration="800" />
              </div>
              <div class="stat-label">{{ stat.label }}</div>
            </div>
          </div>
          <div class="stat-bar"></div>
        </div>
      </el-col>
    </el-row>

    <el-row :gutter="12" class="main-content">
      <el-col :xs="24" :lg="16">
        <el-card shadow="never" class="content-card">
          <template #header>
            <div class="card-header">
              <span class="card-title">
                <span class="card-title-icon">📋</span>
                最近生成的脚本
              </span>
              <el-button type="primary" text @click="$router.push('/scripts')">
                查看全部 →
              </el-button>
            </div>
          </template>
          <div v-loading="loading" class="table-wrap">
            <el-table :data="recentScripts" stripe v-if="recentScripts.length > 0" class="script-table">
              <el-table-column prop="id" label="#" width="55" align="center">
                <template #default="{ $index }">
                  <span class="row-index">{{ $index + 1 }}</span>
                </template>
              </el-table-column>
              <el-table-column label="车型" min-width="160">
                <template #default="{ row }">
                  <div class="model-cell">
                    <span class="model-dot" :style="{ background: getModelColor(row.style_type) }"></span>
                    <span>{{ row.model?.model_name || '-' }}</span>
                  </div>
                </template>
              </el-table-column>
              <el-table-column prop="style_type" label="风格" width="110" align="center">
                <template #default="{ row }">
                  <el-tag size="small" :type="getStyleTagType(row.style_type)" effect="light">
                    {{ row.style_type }}
                  </el-tag>
                </template>
              </el-table-column>
              <el-table-column prop="topic" label="主题" min-width="140" show-overflow-tooltip />
              <el-table-column label="生成时间" width="155" align="center">
                <template #default="{ row }">
                  <span class="time-text">{{ formatTime(row.created_at) }}</span>
                </template>
              </el-table-column>
              <el-table-column label="" width="80" align="center" fixed="right">
                <template #default="{ row }">
                  <el-button type="primary" link size="small" @click="$router.push('/scripts/' + row.id)">
                    详情
                  </el-button>
                </template>
              </el-table-column>
            </el-table>
            <div v-else class="empty-state">
              <div class="empty-emoji">🎬</div>
              <p>还没有生成过脚本</p>
              <el-button type="primary" @click="$router.push('/generate')">
                ✨ 立即生成第一个脚本
              </el-button>
            </div>
          </div>
        </el-card>

        <el-dialog v-model="policyDetailVisible" :title="policyDetailData.title || '政策解读详情'" width="720px" destroy-on-close append-to-body>
          <div class="policy-detail-body" v-loading="policyDetailLoading">
            <div v-if="!policyDetailData.id" style="text-align:center;padding:30px;color:#909399;">暂无数据</div>
            <template v-else>
              <el-tabs v-model="policyActiveTab">
                <el-tab-pane label="📝 政策摘要" name="summary">
                  <div class="detail-section markdown-body" v-html="renderMD(policyDetailData.summary || '暂无摘要')"></div>
                </el-tab-pane>
                <el-tab-pane label="💡 核心结论" name="conclusion">
                  <div class="detail-section markdown-body" v-html="renderMD(policyDetailData.conclusion || '暂无结论')"></div>
                </el-tab-pane>
                <el-tab-pane label="📅 行动方案" name="plan">
                  <div class="detail-section markdown-body" v-html="renderMD(policyDetailData.monthly_plan || '暂无方案')"></div>
                </el-tab-pane>
              </el-tabs>
            </template>
          </div>
          <template #footer>
            <el-button @click="policyDetailVisible = false">关闭</el-button>
            <el-button type="primary" @click="$router.push('/policy'); policyDetailVisible = false">前往解读页</el-button>
            <el-button v-if="policyDetailData.status === 1" type="success" :loading="policyExporting" @click="exportPolicyPDF(policyDetailData)">导出 PDF</el-button>
          </template>
        </el-dialog>

        <el-card shadow="never" class="content-card">
          <template #header>
            <div class="card-header">
              <span class="card-title">
                <span class="card-title-icon">📜</span>
                最近政策解读
              </span>
              <el-button type="primary" text @click="$router.push('/policy')">
                查看全部 →
              </el-button>
            </div>
          </template>
          <div v-loading="loadingPolicy" class="table-wrap">
            <el-table :data="recentPolicies" stripe v-if="recentPolicies.length > 0" class="script-table">
              <el-table-column prop="id" label="#" width="55" align="center">
                <template #default="{ $index }">
                  <span class="row-index">{{ $index + 1 }}</span>
                </template>
              </el-table-column>
              <el-table-column prop="title" label="政策名称" min-width="200" show-overflow-tooltip />
              <el-table-column prop="status" label="状态" width="100" align="center">
                <template #default="{ row }">
                  <el-tag size="small" :type="row.status === 1 ? 'success' : 'info'" effect="light">
                    {{ row.status === 1 ? '已完成' : '待分析' }}
                  </el-tag>
                </template>
              </el-table-column>
              <el-table-column label="解读时间" width="155" align="center">
                <template #default="{ row }">
                  <span class="time-text">{{ formatTime(row.created_at) }}</span>
                </template>
              </el-table-column>
              <el-table-column label="操作" width="130" align="center" fixed="right">
                <template #default="{ row }">
                  <el-button type="primary" link size="small" @click="goPolicyDetail(row)">查看</el-button>
                  <el-button v-if="row.status === 1" type="success" link size="small" :loading="row._exporting" @click="exportPolicyPDF(row)">导出</el-button>
                </template>
              </el-table-column>
            </el-table>
            <div v-else class="empty-state">
              <div class="empty-emoji">📋</div>
              <p>还没有解读过政策文档</p>
              <el-button type="primary" @click="$router.push('/policy')">
                🔍 开始政策解读
              </el-button>
            </div>
          </div>
        </el-card>
      </el-col>

      <el-col :xs="24" :lg="8">
        <el-card shadow="never" class="content-card sidebar-card">
          <template #header>
            <span class="card-title">
              <span class="card-title-icon">📊</span>
              风格分布
            </span>
          </template>
          <div class="style-chart">
            <div v-for="(count, style) in styleDistribution" :key="style" class="style-bar-item">
              <div class="style-bar-header">
                <span class="style-name">{{ style }}</span>
                <span class="style-count"><b>{{ count }}</b> 篇</span>
              </div>
              <div class="style-bar-track">
                <div class="style-bar-fill" :style="{ width: getPercentage(count) + '%', background: getStyleColor(style) }"></div>
              </div>
            </div>
            <div v-if="Object.keys(styleDistribution).length === 0" class="sidebar-empty"><span>暂无数据</span></div>
          </div>
        </el-card>

        <el-card shadow="never" class="content-card sidebar-card">
          <template #header>
            <span class="card-title">
              <span class="card-title-icon">🏆</span>
              热门车型 TOP5
            </span>
          </template>
          <div class="top-models">
            <div v-for="(item, idx) in topModels" :key="item.model_name" class="model-rank-item">
              <span class="rank-num" :class="{ 'top3': idx < 3, 'gold': idx === 0, 'silver': idx === 1, 'bronze': idx === 2 }">
                {{ idx + 1 }}
              </span>
              <div class="rank-body">
                <span class="model-name">{{ item.model_name }}</span>
                <div class="model-bar-bg">
                  <div class="model-bar-fill" :style="{ width: getTopModelPercent(item.count) + '%' }"></div>
                </div>
              </div>
              <span class="model-count">{{ item.count }}篇</span>
            </div>
            <div v-if="topModels.length === 0" class="sidebar-empty"><span>暂无数据</span></div>
          </div>
        </el-card>

        <el-card shadow="never" class="content-card sidebar-card">
          <div class="quick-actions-card">
            <div class="quick-action-item" @click="$router.push('/generate')">
              <span class="qa-emoji">✨</span><span class="qa-label">生成新脚本</span>
            </div>
            <div class="quick-action-item" @click="$router.push('/policy')">
              <span class="qa-emoji">📋</span><span class="qa-label">政策解读</span>
            </div>
            <div class="quick-action-item" @click="$router.push('/knowledge')">
              <span class="qa-emoji">📒</span><span class="qa-label">管理知识库</span>
            </div>
            <div class="quick-action-item" @click="$router.push('/templates')">
              <span class="qa-emoji">✏️</span><span class="qa-label">自定义提示词</span>
            </div>
            <div class="quick-action-item" @click="$router.push('/settings')">
              <span class="qa-emoji">⚙️</span><span class="qa-label">AI配置</span>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import api from '@/api'
import { useUserStore } from '@/stores/user'
import MarkdownIt from 'markdown-it'

const md = new MarkdownIt({ html: true, breaks: true })

const userStore = useUserStore()
const loading = ref(false)
const loadingPolicy = ref(false)
const stats = ref<any[]>([])
const recentScripts = ref<any[]>([])
const recentPolicies = ref<any[]>([])
const styleDistribution = ref<Record<string, number>>({})
const topModels = ref<any[]>([])

const policyDetailVisible = ref(false)
const policyDetailLoading = ref(false)
const policyExporting = ref(false)
const policyActiveTab = ref('summary')
const policyDetailData = ref<any>({})

const username = computed(() => userStore.username || '用户')

const greeting = computed(() => {
  const hour = new Date().getHours()
  if (hour < 6) return '夜深了'
  if (hour < 9) return '早上好'
  if (hour < 12) return '上午好'
  if (hour < 14) return '中午好'
  if (hour < 18) return '下午好'
  if (hour < 22) return '晚上好'
  return '夜深了'
})

const currentDate = computed(() => {
  const now = new Date()
  const days = ['周日','周一','周二','周三','周四','周五','周六']
  return now.getFullYear() + '年' + (now.getMonth() + 1) + '月' + now.getDate() + '日 ' + days[now.getDay()]
})

onMounted(async () => {
  await fetchStats()
})

async function fetchStats() {
  loading.value = true
  try {
    const res = await api.get('/settings/stats/overview')
    const data = res.data
    stats.value = [
      { label: '总脚本数', value: data.total_scripts || 0, emoji: '📄', color: '#409EFF' },
      { label: '今日新增', value: data.today_scripts || 0, emoji: '📅', color: '#67C23A' },
      { label: '本周新增', value: data.week_scripts || 0, emoji: '📈', color: '#E6A23C' },
      { label: '车型总数', value: data.total_models || 0, emoji: '🚗', color: '#F56C6C' }
    ]
    styleDistribution.value = data.style_distribution || {}
    topModels.value = data.top_models || []

    const scriptsRes = await api.get('/scripts', { params: { page: 1, page_size: 8 } })
    recentScripts.value = scriptsRes.data.items || []
  } catch (e) {
    console.error(e)
  } finally {
    loading.value = false
  }

  loadingPolicy.value = true
  try {
    const policyRes = await api.get('/policy/interpretations', { params: { page: 1, page_size: 5 } })
    recentPolicies.value = policyRes.data.items || []
  } catch (e) {
    console.error(e)
  } finally {
    loadingPolicy.value = false
  }
}

function renderMD(text: string): string {
  if (!text) return ''
  return md.render(text)
}

async function goPolicyDetail(row: any) {
  policyDetailVisible.value = true
  policyDetailLoading.value = true
  policyActiveTab.value = 'summary'
  policyDetailData.value = { ...row }
  try {
    const res = await api.get('/policy/interpretations/' + row.id)
    policyDetailData.value = res.data
  } catch (e) {
    console.error(e)
  } finally {
    policyDetailLoading.value = false
  }
}

async function exportPolicyPDF(row: any) {
  policyExporting.value = true
  try {
    const res = await api.post('/policy/export/' + row.id, null, {
      responseType: 'blob',
      headers: { 'Content-Type': 'application/json' }
    })
    const url = window.URL.createObjectURL(new Blob([res.data]))
    const link = document.createElement('a')
    link.href = url
    const cd = res.headers['content-disposition'] || ''
    const fnameMatch = cd.match(/filename\*?=(?:UTF-8''|"?)([^";]+)/)
    link.download = decodeURIComponent(fnameMatch?.[1] || ('政策解读_' + Date.now() + '.pdf'))
    link.click()
    window.URL.revokeObjectURL(url)
  } catch (e) {
    console.error(e)
  } finally {
    policyExporting.value = false
  }
}

function getStyleTagType(style: string): string {
  const map: Record<string,string> = { '豪爽促销型':'danger', '专业避坑型':'', '温馨家庭型':'success', '技术解析型':'warning' }
  return map[style] || 'info'
}
function getStyleColor(style: string): string {
  const map: Record<string,string> = { '豪爽促销型':'#F56C6C', '专业避坑型':'#409EFF', '温馨家庭型':'#67C23A', '技术解析型':'#E6A23C' }
  return map[style] || '#909399'
}
function getModelColor(style: string): string { return getStyleColor(style) }
function getPercentage(count: number): number {
  const total = Object.values(styleDistribution.value).reduce((a,b)=>a+b,0)
  return total > 0 ? Math.round((count / total) * 100) : 0
}
function getTopModelPercent(count: number): number {
  const max = Math.max(...topModels.value.map((m:any)=>m.count), 1)
  return Math.round((count / max) * 100)
}
function formatTime(timeStr: string): string {
  if (!timeStr) return ''
  const d = new Date(timeStr)
  const now = new Date()
  const isToday = d.toDateString() === now.toDateString()
  if (isToday) return d.toLocaleTimeString('zh-CN',{hour:'2-digit',minute:'2-digit'})
  return d.toLocaleDateString('zh-CN',{month:'2-digit',day:'2-digit'}) + ' ' + d.toLocaleTimeString('zh-CN',{hour:'2-digit',minute:'2-digit'})
}
</script>

<style scoped>
.dashboard { padding: 0; max-width: 1440px; margin: 0 auto; }
.page-header { display:flex; justify-content:space-between; align-items:flex-end; margin-bottom:12px; padding:0; }
.page-title { font-size:18px; font-weight:700; color:#303133; margin:0; letter-spacing:-0.3px; }
.welcome-text { font-size:13px; color:#909399; margin:0; }
.date-info { font-size:12px; color:#c0c4cc; background:#f5f7fa; padding:4px 12px; border-radius:14px; }

.stat-cards { margin-bottom:12px; }
.stat-card { border-radius:8px; background:#fff; border:1px solid #ebeef5; overflow:hidden; transition:all .25s ease; cursor:default; height:100%; }
.stat-card:hover { transform:translateY(-2px); box-shadow:0 4px 16px rgba(0,0,0,.06); border-color:var(--accent); }
.stat-card-inner { display:flex; align-items:center; gap:12px; padding:12px 14px 10px; }
.stat-icon-wrap { width:40px; height:40px; border-radius:10px; display:flex; align-items:center; justify-content:center; background:var(--accent); opacity:.12; flex-shrink:0; }
.stat-emoji { font-size:20px; line-height:1; }
.stat-body { flex:1; min-width:0; }
.stat-value { font-size:22px; font-weight:700; color:#303133; line-height:1.2; font-variant-numeric:tabular-nums; }
.stat-label { font-size:12px; color:#909399; margin-top:1px; }
.stat-bar { height:2px; background:var(--accent); opacity:.6; }

.main-content { margin-bottom:0; display:flex; align-items:stretch; }
.main-content > .el-col { display:flex; flex-direction:column; }
.main-content > .el-col:last-child .sidebar-card { flex-shrink:0; }
.main-content > .el-col:last-child .sidebar-card:last-child { flex:1; }

.content-card { border-radius:8px; margin-bottom:12px; border:1px solid #ebeef5; }
.content-card :deep(.el-card__header) { padding:10px 14px; border-bottom:1px solid #f0f0f0; }
.content-card :deep(.el-card__body) { padding:10px 14px; }

.card-header { display:flex; justify-content:space-between; align-items:center; }
.card-title { font-size:14px; font-weight:600; color:#303133; display:flex; align-items:center; gap:6px; }
.card-title-icon { font-size:14px; }

.script-table { --el-table-border-color:#f0f0f0; --el-table-header-bg-color:#fafbfc; }
.script-table :deep(th) { background:#fafbfc !important; font-size:12px; color:#606266; font-weight:600; padding:8px 0; }
.script-table :deep(td) { font-size:12px; padding:7px 0; }
.row-index { display:inline-flex; align-items:center; justify-content:center; width:20px; height:20px; border-radius:4px; background:#f5f7fa; color:#909399; font-size:11px; font-weight:500; }
.model-cell { display:flex; align-items:center; gap:6px; }
.model-dot { width:6px; height:6px; border-radius:50%; flex-shrink:0; }
.time-text { color:#909399; font-size:11px; }
.table-wrap { min-height:120px; }
.empty-state { display:flex; flex-direction:column; align-items:center; padding:28px 0; gap:8px; }
.empty-emoji { font-size:36px; }
.empty-state p { color:#909399; margin:0; font-size:13px; }

.sidebar-card :deep(.el-card__body) { padding:10px 14px; }
.style-chart { min-height:60px; }
.style-bar-item { margin-bottom:12px; }
.style-bar-item:last-child { margin-bottom:0; }
.style-bar-header { display:flex; justify-content:space-between; align-items:center; margin-bottom:4px; }
.style-name { font-size:12px; color:#606266; font-weight:500; }
.style-count { font-size:11px; color:#909399; }
.style-count b { color:#303133; font-weight:600; }
.style-bar-track { height:6px; background:#f0f2f5; border-radius:3px; overflow:hidden; }
.style-bar-fill { height:100%; border-radius:3px; transition:width .4s ease; }

.top-models { min-height:50px; }
.model-rank-item { display:flex; align-items:center; gap:8px; padding:7px 0; border-bottom:1px solid #f5f5f5; }
.model-rank-item:last-child { border-bottom:none; }
.rank-num { width:20px; height:20px; border-radius:6px; background:#f0f0f0; display:flex; align-items:center; justify-content:center; font-size:11px; font-weight:700; color:#909399; flex-shrink:0; }
.rank-num.top3 { color:#fff; }
.rank-num.gold { background:linear-gradient(135deg,#FFD700,#FFA500); }
.rank-num.silver { background:linear-gradient(135deg,#C0C0C0,#A0A0A0); }
.rank-num.bronze { background:linear-gradient(135deg,#CD7F32,#B8860B); }
.rank-body { flex:1; min-width:0; display:flex; flex-direction:column; gap:2px; }
.model-name { font-size:12px; color:#303133; font-weight:500; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }
.model-bar-bg { height:3px; background:#f0f2f5; border-radius:2px; overflow:hidden; }
.model-bar-fill { height:100%; background:linear-gradient(90deg,#409EFF,#66b1ff); border-radius:2px; transition:width .4s ease; }
.model-count { font-size:11px; color:#909399; flex-shrink:0; font-variant-numeric:tabular-nums; }

.sidebar-empty { display:flex; align-items:center; justify-content:center; height:50px; color:#c0c4cc; font-size:12px; }

.quick-actions-card { display:flex; flex-direction:column; gap:6px; padding:0; flex:1; }
.quick-action-item { display:flex; align-items:center; gap:10px; width:100%; flex:1; padding:10px 14px; border-radius:8px; background:#fff; border:1px solid #ebeef5; cursor:pointer; transition:all .2s ease; }
.quick-action-item:hover { box-shadow:0 2px 10px rgba(0,0,0,.04); border-color:#409EFF; background:#ecf5ff; }
.qa-emoji { font-size:18px; }
.qa-label { font-size:13px; font-weight:600; color:#303133; }

.policy-detail-body { min-height: 200px; max-height: 500px; overflow-y: auto; }
.detail-section { padding: 12px 0; line-height: 1.8; font-size: 14px; }
.detail-section :deep(table) { width:100%; border-collapse:collapse; margin:10px 0; }
.detail-section :deep(th), .detail-section :deep(td) { border:1px solid #e4e7ed; padding:7px 10px; text-align:left; font-size:13px; }
.detail-section :deep(th) { background:#f5f7fa; font-weight:600; }

@media (max-width:992px) {
  .stat-cards .el-col { margin-bottom:8px; }
  .page-header { flex-direction:column; align-items:flex-start; gap:4px; }
}
@media (max-width:768px) {
  .dashboard { padding:0; }
  .stat-card-inner { padding:10px 12px 8px; gap:10px; }
  .stat-icon-wrap { width:36px; height:36px; border-radius:8px; }
  .stat-emoji { font-size:18px; }
  .stat-value { font-size:20px; }
  .content-card { margin-bottom:10px; }
}
</style>

<script lang="ts">
export default {
  components: {
    CountTo: {
      props: { endVal:{type:Number,default:0}, duration:{type:Number,default:800} },
      data:()=>({current:0}),
      mounted(){const step=this.endVal/(this.duration/16);const t=setInterval(()=>{this.current+=step;if(this.current>=this.endVal){this.current=this.endVal;clearInterval(t)}},16)},
      render(ctx:any){return Math.floor(ctx.current)}
    }
  }
}
</script>
