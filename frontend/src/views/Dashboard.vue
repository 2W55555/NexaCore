<template>
  <div class="dashboard page-wrapper">
    <!-- 顶部欢迎区 -->
    <div class="welcome-banner theme-card">
      <div class="welcome-content">
        <div class="welcome-text-group">
          <h1 class="welcome-title">
            <span class="greeting">{{ greeting }}</span>，{{ username }}
          </h1>
          <p class="welcome-subtitle">开始您今天的智能创作之旅</p>
        </div>
        <div class="welcome-actions">
          <el-button type="primary" class="action-btn" @click="$router.push('/generate')">
            <svg class="btn-svg-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 2L15.09 8.26L22 9.27L17 14.14L18.18 21.02L12 17.77L5.82 21.02L7 14.14L2 9.27L8.91 8.26L12 2Z"/></svg>
            <span>新建脚本</span>
          </el-button>
        </div>
      </div>
      <div class="date-badge">{{ currentDate }}</div>
    </div>

    <!-- 统计卡片区 -->
    <div class="stat-cards">
      <div class="stat-grid">
        <div class="stat-item theme-card" v-for="stat in stats" :key="stat.label" :style="{ '--accent': stat.color }">
          <div class="stat-card-header">
            <div class="stat-icon-wrap" :style="{ background: stat.color + '15' }">
              <component :is="stat.icon" class="stat-svg-icon" :style="{ color: stat.color }" />
            </div>
          </div>
          <div class="stat-card-body">
            <div class="stat-value">
              <count-to :end-val="stat.value" :duration="800" />
            </div>
            <div class="stat-label">{{ stat.label }}</div>
          </div>
        </div>
      </div>
    </div>

    <!-- 常用功能区 -->
    <div class="section-card theme-card">
      <div class="section-header">
        <h3 class="section-title">
          <svg class="title-svg-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"/></svg>
          常用功能
        </h3>
      </div>
      <div class="function-grid">
        <div class="function-item theme-card" @click="$router.push('/generate')">
          <div class="function-icon" style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);">
            <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M12 2L15.09 8.26L22 9.27L17 14.14L18.18 21.02L12 17.77L5.82 21.02L7 14.14L2 9.27L8.91 8.26L12 2Z"/></svg>
          </div>
          <div class="function-info">
            <div class="function-name">脚本生成器</div>
            <div class="function-desc">AI 智能生成视频脚本</div>
          </div>
        </div>
        <div class="function-item theme-card" @click="$router.push('/scripts')">
          <div class="function-icon" style="background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);">
            <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M14 2H6C4.9 2 4 2.9 4 4V20C4 21.1 4.9 22 6 22H18C19.1 22 20 21.1 20 20V8L14 2Z"/><polyline points="14 2 14 8 20 8"/></svg>
          </div>
          <div class="function-info">
            <div class="function-name">脚本库</div>
            <div class="function-desc">管理所有脚本内容</div>
          </div>
        </div>
        <div class="function-item theme-card" @click="$router.push('/knowledge')">
          <div class="function-icon" style="background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);">
            <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/><path d="M6.5 2H20V22H6.5A2.5 2.5 0 0 1 4 19.5V4.5A2.5 2.5 0 0 1 6.5 2Z"/></svg>
          </div>
          <div class="function-info">
            <div class="function-name">知识库</div>
            <div class="function-desc">车型知识与话术</div>
          </div>
        </div>
        <div class="function-item theme-card" @click="$router.push('/templates')">
          <div class="function-icon" style="background: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%);">
            <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M12 20H21"/><path d="M16.5 3.5C17.33 2.67 18.67 2.67 19.5 3.5C20.33 4.33 20.33 5.67 19.5 6.5L7 19L3 20L4 16L16.5 3.5Z"/></svg>
          </div>
          <div class="function-info">
            <div class="function-name">提示词</div>
            <div class="function-desc">自定义 AI 提示词</div>
          </div>
        </div>
        <div class="function-item theme-card" @click="$router.push('/policy')">
          <div class="function-icon" style="background: linear-gradient(135deg, #fa709a 0%, #fee140 100%);">
            <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M14 2H6C4.9 2 4 2.9 4 4V20C4 21.1 4.9 22 6 22H18C19.1 22 20 21.1 20 20V8L14 2Z"/><polyline points="14 2 14 8 20 8"/><path d="M9 15L12 18L15 15"/></svg>
          </div>
          <div class="function-info">
            <div class="function-name">政策解读</div>
            <div class="function-desc">最新政策智能分析</div>
          </div>
        </div>
        <div class="function-item theme-card" @click="$router.push('/livestream')">
          <div class="function-icon" style="background: linear-gradient(135deg, #a8edea 0%, #fed6e3 100%);">
            <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><polygon points="23 7 16 12 23 17 23 7"/><rect x="1" y="5" width="15" height="14" rx="2" ry="2"/></svg>
          </div>
          <div class="function-info">
            <div class="function-name">直播管理</div>
            <div class="function-desc">直播间数据监控</div>
          </div>
        </div>
      </div>
    </div>

    <!-- 最近脚本和政策解读 -->
    <div class="content-grid">
      <div class="content-column">
        <div class="section-card theme-card">
          <div class="section-header">
            <h3 class="section-title">
              <svg class="title-svg-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M14 2H6C4.9 2 4 2.9 4 4V20C4 21.1 4.9 22 6 22H18C19.1 22 20 21.1 20 20V8L14 2Z"/><polyline points="14 2 14 8 20 8"/><line x1="16" y1="13" x2="8" y2="13"/><line x1="16" y1="17" x2="8" y2="17"/></svg>
              最近生成的脚本
            </h3>
            <el-button type="primary" text class="view-all-btn" @click="$router.push('/scripts')">
              查看全部
              <span class="btn-arrow">→</span>
            </el-button>
          </div>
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
                    <span>{{ row.model && row.model.model_name ? row.model.model_name : '-' }}</span>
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
            </el-table>
            <div v-else class="empty-state">
              <svg class="empty-svg-icon" viewBox="0 0 24 24" fill="none" stroke="#c0c8d4" stroke-width="1.2" stroke-linecap="round" stroke-linejoin="round"><path d="M14 2H6C4.9 2 4 2.9 4 4V20C4 21.1 4.9 22 6 22H18C19.1 22 20 21.1 20 20V8L14 2Z"/><polyline points="14 2 14 8 20 8"/><line x1="16" y1="13" x2="8" y2="13"/><line x1="16" y1="17" x2="8" y2="17"/></svg>
              <p>还没有生成过脚本</p>
              <el-button type="primary" @click="$router.push('/generate')">
                立即生成第一个脚本
              </el-button>
            </div>
          </div>
        </div>

        <div class="section-card theme-card">
          <div class="section-header">
            <h3 class="section-title">
              <svg class="title-svg-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M14 2H6C4.9 2 4 2.9 4 4V20C4 21.1 4.9 22 6 22H18C19.1 22 20 21.1 20 20V8L14 2Z"/><polyline points="14 2 14 8 20 8"/><path d="M9 15L12 18L15 15"/></svg>
              最近政策解读
            </h3>
            <el-button type="primary" text class="view-all-btn" @click="$router.push('/policy')">
              查看全部
              <span class="btn-arrow">→</span>
            </el-button>
          </div>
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
            </el-table>
            <div v-else class="empty-state">
              <svg class="empty-svg-icon" viewBox="0 0 24 24" fill="none" stroke="#c0c8d4" stroke-width="1.2" stroke-linecap="round" stroke-linejoin="round"><path d="M14 2H6C4.9 2 4 2.9 4 4V20C4 21.1 4.9 22 6 22H18C19.1 22 20 21.1 20 20V8L14 2Z"/><polyline points="14 2 14 8 20 8"/><path d="M9 15L12 18L15 15"/></svg>
              <p>还没有解读过政策文档</p>
              <el-button type="primary" @click="$router.push('/policy')">
                开始政策解读
              </el-button>
            </div>
          </div>
        </div>
      </div>

      <!-- 右侧边栏 -->
      <div class="sidebar-column">
        <div class="section-card theme-card sidebar-card">
          <div class="section-header">
            <span class="section-title">
              <svg class="title-svg-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><line x1="18" y1="20" x2="18" y2="10"/><line x1="12" y1="20" x2="12" y2="4"/><line x1="6" y1="20" x2="6" y2="14"/></svg>
              风格分布
            </span>
          </div>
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
            <div v-if="Object.keys(styleDistribution).length === 0" class="sidebar-empty">
              <span>暂无数据</span>
            </div>
          </div>
        </div>

        <div class="section-card theme-card sidebar-card">
          <div class="section-header">
            <span class="section-title">
              <svg class="title-svg-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/></svg>
              热门车型 TOP5
            </span>
          </div>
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
            <div v-if="topModels.length === 0" class="sidebar-empty">
              <span>暂无数据</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, h } from 'vue'
import api from '@/api'
import { useUserStore } from '@/stores/user'

const userStore = useUserStore()
const loading = ref(false)
const loadingPolicy = ref(false)
const stats = ref<any[]>([])
const recentScripts = ref<any[]>([])
const recentPolicies = ref<any[]>([])
const styleDistribution = ref<Record<string, number>>({})
const topModels = ref<any[]>([])

const SvgDoc = () => h('svg', { width: 26, height: 26, viewBox: '0 0 24 24', fill: 'none', stroke: 'currentColor', 'stroke-width': 1.8, 'stroke-linecap': 'round', 'stroke-linejoin': 'round' }, [
  h('path', { d: 'M14 2H6C4.9 2 4 2.9 4 4V20C4 21.1 4.9 22 6 22H18C19.1 22 20 21.1 20 20V8L14 2Z' }),
  h('polyline', { points: '14 2 14 8 20 8' })
])
const SvgCalendar = () => h('svg', { width: 26, height: 26, viewBox: '0 0 24 24', fill: 'none', stroke: 'currentColor', 'stroke-width': 1.8, 'stroke-linecap': 'round', 'stroke-linejoin': 'round' }, [
  h('rect', { x: '3', y: '4', width: '18', height: '18', rx: '2', ry: '2' }),
  h('line', { x1: '16', y1: '2', x2: '16', y2: '6' }),
  h('line', { x1: '8', y1: '2', x2: '8', y2: '6' }),
  h('line', { x1: '3', y1: '10', x2: '21', y2: '10' })
])
const SvgTrend = () => h('svg', { width: 26, height: 26, viewBox: '0 0 24 24', fill: 'none', stroke: 'currentColor', 'stroke-width': 1.8, 'stroke-linecap': 'round', 'stroke-linejoin': 'round' }, [
  h('polyline', { points: '23 6 13.5 15.5 8.5 10.5 1 18' }),
  h('polyline', { points: '17 6 23 6 23 12' })
])
const SvgCar = () => h('svg', { width: 26, height: 26, viewBox: '0 0 24 24', fill: 'none', stroke: 'currentColor', 'stroke-width': 1.8, 'stroke-linecap': 'round', 'stroke-linejoin': 'round' }, [
  h('path', { d: 'M5 17H4C2.9 17 2 16.1 2 15V12C2 10.9 2.9 10 4 10H6L8.5 5.5C9.1 4.6 10.2 4 11.3 4H16.7C17.8 4 18.9 4.6 19.5 5.5L22 10H20C21.1 10 22 10.9 22 12V15C22 16.1 21.1 17 20 17H19' }),
  h('path', { d: 'M7 17C7 18.1 7.9 19 9 19C10.1 19 11 18.1 11 17' }),
  h('path', { d: 'M16 17C16 18.1 16.9 19 18 19C19.1 19 20 18.1 20 17' })
])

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
      { label: '总脚本数', value: data.total_scripts || 0, icon: SvgDoc, color: '#409EFF' },
      { label: '今日新增', value: data.today_scripts || 0, icon: SvgCalendar, color: '#67C23A' },
      { label: '本周新增', value: data.week_scripts || 0, icon: SvgTrend, color: '#E6A23C' },
      { label: '车型总数', value: data.total_models || 0, icon: SvgCar, color: '#F56C6C' }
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
.dashboard { 
}

/* ===== 欢迎横幅 ===== */
.welcome-banner {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 24px 28px;
  background: linear-gradient(135deg, rgba(255,255,255,0.95) 0%, rgba(240,247,255,0.8) 100%);
  backdrop-filter: blur(10px);
  border: 1px solid rgba(22, 119, 255, 0.15);
  box-shadow: 0 4px 16px rgba(0, 82, 217, 0.08);
  position: relative;
  overflow: hidden;
}

.welcome-banner::before {
  content: '';
  position: absolute;
  top: -50%;
  right: -50%;
  width: 200%;
  height: 200%;
  background: radial-gradient(circle, rgba(22, 119, 255, 0.03) 0%, transparent 70%);
  pointer-events: none;
}

.welcome-content {
  display: flex;
  align-items: center;
  gap: 24px;
  flex: 1;
  position: relative;
  z-index: 1;
}

.welcome-text-group {
  flex: 1;
}

.welcome-title {
  font-size: 26px;
  font-weight: 700;
  color: var(--text-primary);
  margin: 0;
  letter-spacing: -0.5px;
}

.greeting {
  background: linear-gradient(135deg, #1677ff 0%, #4096ff 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.welcome-subtitle {
  font-size: 14px;
  color: var(--text-secondary);
  margin: 6px 0 0 0;
}

.welcome-actions {
  display: flex;
  gap: 12px;
}

.action-btn {
  height: 42px;
  padding: 0 24px;
  font-size: 15px;
  font-weight: 600;
  border-radius: 10px;
  background: linear-gradient(135deg, #1677ff 0%, #4096ff 100%);
  box-shadow: 0 4px 14px rgba(22, 119, 255, 0.3);
  transition: all 0.2s ease;
}

.action-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 6px 20px rgba(22, 119, 255, 0.4);
}

.btn-icon {
  font-size: 18px;
  margin-right: 6px;
}

.btn-svg-icon {
  width: 18px;
  height: 18px;
  margin-right: 6px;
}

.date-badge {
  padding: 8px 16px;
  background: linear-gradient(135deg, #f0f7ff 0%, #e6f2ff 100%);
  border: 1px solid rgba(22, 119, 255, 0.15);
  border-radius: 12px;
  font-size: 13px;
  font-weight: 600;
  color: var(--text-regular);
  white-space: nowrap;
  position: relative;
  z-index: 1;
}

/* ===== 统计卡片 ===== */
.stat-cards { margin-bottom:20px; }
.stat-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16px;
}
@media (max-width: 992px) {
  .stat-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}
@media (max-width: 600px) {
  .stat-grid {
    grid-template-columns: 1fr;
  }
}
.stat-item { 
  border-radius:14px; 
  background:linear-gradient(135deg, #ffffff 0%, #fafcff 100%); 
  border:1px solid rgba(22, 119, 255, 0.12); 
  overflow:hidden; 
  transition:all .25s ease; 
  cursor:default; 
  height:100%; 
  box-shadow:0 2px 12px rgba(0, 82, 217, 0.06);
  padding: 20px;
  display: flex;
  flex-direction: column;
  gap: 12px;
}
.stat-item:hover { 
  transform:translateY(-4px); 
  box-shadow:0 12px 32px rgba(0, 82, 217, 0.15); 
  border-color:rgba(22, 119, 255, 0.25);
}
.stat-card-header { 
  display: flex; 
  justify-content: space-between; 
  align-items: flex-start; 
}
.stat-icon-wrap { 
  width:52px; 
  height:52px; 
  border-radius:14px; 
  display:flex; 
  align-items:center; 
  justify-content:center; 
  flex-shrink:0;
  transition: all 0.25s ease;
}
.stat-emoji { font-size:26px; line-height:1; }
.stat-svg-icon { width:26px; height:26px; }
.stat-item:hover .stat-icon-wrap {
  transform: scale(1.05);
}
.stat-card-body { 
  flex:1; 
  min-width:0; 
  display: flex;
  flex-direction: column;
  justify-content: flex-end;
}
.stat-value { 
  font-size:30px; 
  font-weight:800; 
  color:#1a1a2e; 
  line-height:1.2; 
  font-variant-numeric:tabular-nums;
  letter-spacing: -1px;
}
.stat-label { 
  font-size:13px; 
  color:#6a7280; 
  margin-top:4px; 
  font-weight:500;
}

/* ===== 主内容网格 ===== */
.content-grid {
  display: grid;
  grid-template-columns: 1fr 380px;
  gap: 20px;
  align-items: start;
}

@media (max-width: 1200px) {
  .content-grid {
    grid-template-columns: 1fr;
  }
}

.content-column {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.sidebar-column {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

/* ===== 区块卡片 ===== */
.section-card {
  border-radius:16px; 
  background:linear-gradient(135deg, #ffffff 0%, #fafcff 100%); 
  border:1px solid rgba(22, 119, 255, 0.12); 
  box-shadow:0 4px 16px rgba(0, 82, 217, 0.08);
  padding: 22px;
  transition: all 0.25s ease;
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
  padding-bottom: 16px;
  border-bottom: 1px solid rgba(22, 119, 255, 0.08);
}

.section-title {
  font-size: 17px;
  font-weight: 700;
  color: var(--text-primary);
  display: flex;
  align-items: center;
  gap: 10px;
  margin: 0;
}

.title-icon {
  font-size: 20px;
}

.title-svg-icon {
  width: 20px;
  height: 20px;
  flex-shrink: 0;
}

.view-all-btn {
  font-size: 13px;
  font-weight: 600;
  color: var(--primary);
  padding: 8px 16px;
  background: var(--primary-light);
  border-radius: 8px;
  transition: all 0.2s ease;
}

.view-all-btn:hover {
  background: var(--primary-lighter);
  color: var(--primary-dark);
}

.btn-arrow {
  margin-left: 4px;
  transition: transform 0.2s ease;
}

.view-all-btn:hover .btn-arrow {
  transform: translateX(4px);
}

/* ===== 功能网格 ===== */
.function-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 16px;
}

@media (max-width: 992px) {
  .function-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}

@media (max-width: 600px) {
  .function-grid {
    grid-template-columns: 1fr;
  }
}

.function-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 20px 16px;
  border-radius: 14px;
  background: linear-gradient(135deg, #ffffff 0%, #fafcff 100%);
  border: 1px solid rgba(22, 119, 255, 0.12);
  cursor: pointer;
  transition: all 0.25s ease;
  text-align: center;
}

.function-item:hover {
  transform: translateY(-4px);
  box-shadow: 0 12px 32px rgba(0, 82, 217, 0.15);
  border-color: rgba(22, 119, 255, 0.25);
}

.function-icon {
  width: 56px;
  height: 56px;
  border-radius: 14px;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-bottom: 14px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
  transition: all 0.25s ease;
}

.function-item:hover .function-icon {
  transform: scale(1.1) rotate(5deg);
}

.function-icon span {
  font-size: 26px;
  filter: drop-shadow(0 2px 4px rgba(0,0,0,0.2));
}

.function-icon svg {
  filter: drop-shadow(0 2px 4px rgba(0,0,0,0.15));
}

.function-info {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.function-name {
  font-size: 15px;
  font-weight: 700;
  color: var(--text-primary);
}

.function-desc {
  font-size: 12px;
  color: var(--text-secondary);
  line-height: 1.4;
}

/* ===== 表格样式 ===== */
.script-table { --el-table-border-color:rgba(22, 119, 255, 0.12); --el-table-header-bg-color:rgba(240, 247, 255, 0.6); }
.script-table :deep(th) { background:rgba(240, 247, 255, 0.6) !important; font-size:13px; color:#3a4858; font-weight:700; padding:10px 0; }
.script-table :deep(td) { font-size:13px; padding:9px 0; }
.row-index { display:inline-flex; align-items:center; justify-content:center; width:24px; height:24px; border-radius:6px; background:linear-gradient(135deg, #f0f7ff 0%, #e6f2ff 100%); color:#5a6c7d; font-size:12px; font-weight:600; border:1px solid rgba(22, 119, 255, 0.15); }
.model-cell { display:flex; align-items:center; gap:8px; }
.model-dot { width:8px; height:8px; border-radius:50%; flex-shrink:0; box-shadow:0 0 6px currentColor; }
.time-text { color:#6a7280; font-size:12px; }
.table-wrap { min-height:140px; }
.empty-state { display:flex; flex-direction:column; align-items:center; padding:32px 0; gap:12px; }
.empty-emoji { font-size:42px; }
.empty-svg-icon { width:48px; height:48px; margin-bottom:4px; }
.empty-state p { color:#6a7280; margin:0; font-size:14px; }

/* ===== 侧边栏卡片 ===== */
.sidebar-card :deep(.el-card__body) { padding:14px 18px; }
.style-chart { min-height:80px; }
.style-bar-item { margin-bottom:14px; }
.style-bar-item:last-child { margin-bottom:0; }
.style-bar-header { display:flex; justify-content:space-between; align-items:center; margin-bottom:6px; }
.style-name { font-size:13px; color:#3a4858; font-weight:600; }
.style-count { font-size:12px; color:#6a7280; }
.style-count b { color:#1a1a2e; font-weight:700; }
.style-bar-track { height:8px; background:rgba(240, 247, 255, 0.8); border-radius:4px; overflow:hidden; border:1px solid rgba(22, 119, 255, 0.1); }
.style-bar-fill { height:100%; border-radius:4px; transition:width .4s ease; box-shadow:0 0 8px currentColor; }

.top-models { min-height:60px; }
.model-rank-item { display:flex; align-items:center; gap:10px; padding:9px 0; border-bottom:1px solid rgba(240, 247, 255, 0.8); }
.model-rank-item:last-child { border-bottom:none; }
.rank-num { width:24px; height:24px; border-radius:8px; background:linear-gradient(135deg, #f0f7ff 0%, #e6f2ff 100%); display:flex; align-items:center; justify-content:center; font-size:12px; font-weight:700; color:#5a6c7d; flex-shrink:0; border:1px solid rgba(22, 119, 255, 0.15); }
.rank-num.top3 { color:#fff; border:none; }
.rank-num.gold { background:linear-gradient(135deg,#FFD700,#FFA500); box-shadow:0 2px 8px rgba(255, 215, 0, 0.4); }
.rank-num.silver { background:linear-gradient(135deg,#C0C0C0,#A0A0A0); box-shadow:0 2px 8px rgba(192, 192, 192, 0.4); }
.rank-num.bronze { background:linear-gradient(135deg,#CD7F32,#B8860B); box-shadow:0 2px 8px rgba(205, 127, 50, 0.4); }
.rank-body { flex:1; min-width:0; display:flex; flex-direction:column; gap:4px; }
.model-name { font-size:13px; color:#1a1a2e; font-weight:600; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }
.model-bar-bg { height:5px; background:rgba(240, 247, 255, 0.8); border-radius:3px; overflow:hidden; border:1px solid rgba(22, 119, 255, 0.1); }
.model-bar-fill { height:100%; background:linear-gradient(90deg,#409EFF,#80c1ff); border-radius:3px; transition:width .4s ease; box-shadow:0 0 6px rgba(64, 158, 255, 0.5); }
.model-count { font-size:12px; color:#6a7280; flex-shrink:0; font-variant-numeric:tabular-nums; font-weight:500; }

.sidebar-empty { display:flex; align-items:center; justify-content:center; height:60px; color:#90a4b8; font-size:13px; }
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
