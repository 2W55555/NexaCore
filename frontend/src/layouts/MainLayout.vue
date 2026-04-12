<template>
  <el-container class="main-layout">
    <aside
      class="sidebar"
      :class="{ 'sidebar-collapsed': isCollapsed }"
      :style="{ width: isCollapsed ? 'var(--sidebar-collapsed-width)' : 'var(--sidebar-width)' }"
    >
      <div class="logo-area">
        <div class="logo-icon">
          <svg viewBox="0 0 48 48" xmlns="http://www.w3.org/2000/svg">
            <rect width="48" height="48" rx="12" fill="rgba(255,255,255,0.12)"/>
            <path d="M14 32c4-6 10-12 18-14s14-2 20 4c-3 3-8 5-12 4M22 38c3-2 6-4 10-3 1 1 3 3 5 2M34 16c-3-1-6-3-9-1 1 2 3 4 5 3" stroke="#fff" stroke-width="2.5" fill="none" stroke-linecap="round"/>
          </svg>
        </div>
        <transition name="fade-text">
          <span v-if="!isCollapsed" class="logo-text">NexaCore</span>
        </transition>
      </div>

      <div class="menu-container">
        <div class="menu-section">
          <div v-if="!isCollapsed" class="menu-section-title">常用功能</div>
          <el-menu
            :default-active="activeMenu"
            router
            background-color="transparent"
            text-color="#8b9fc0"
            active-text-color="#ffffff"
            :collapse="isCollapsed"
            :collapse-transition="false"
            class="sidebar-menu"
          >
            <el-menu-item index="/">
              <svg class="menu-svg-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="3" width="7" height="7" rx="1.5"/><rect x="14" y="3" width="7" height="7" rx="1.5"/><rect x="3" y="14" width="7" height="7" rx="1.5"/><rect x="14" y="14" width="7" height="7" rx="1.5"/></svg>
              <template #title>工作台</template>
            </el-menu-item>
            <el-menu-item index="/generate">
              <svg class="menu-svg-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M12 2L15.09 8.26L22 9.27L17 14.14L18.18 21.02L12 17.77L5.82 21.02L7 14.14L2 9.27L8.91 8.26L12 2Z"/></svg>
              <template #title>脚本生成器</template>
            </el-menu-item>
            <el-menu-item index="/scripts">
              <svg class="menu-svg-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M14 2H6C4.9 2 4 2.9 4 4V20C4 21.1 4.9 22 6 22H18C19.1 22 20 21.1 20 20V8L14 2Z"/><polyline points="14 2 14 8 20 8"/><line x1="16" y1="13" x2="8" y2="13"/><line x1="16" y1="17" x2="8" y2="17"/><polyline points="10 9 9 9 8 9"/></svg>
              <template #title>脚本库</template>
            </el-menu-item>
          </el-menu>
        </div>

        <div class="menu-section">
          <div v-if="!isCollapsed" class="menu-section-title">知识管理</div>
          <el-menu
            :default-active="activeMenu"
            router
            background-color="transparent"
            text-color="#8b9fc0"
            active-text-color="#ffffff"
            :collapse="isCollapsed"
            :collapse-transition="false"
            class="sidebar-menu"
          >
            <el-menu-item index="/knowledge">
              <svg class="menu-svg-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/><path d="M6.5 2H20V22H6.5A2.5 2.5 0 0 1 4 19.5V4.5A2.5 2.5 0 0 1 6.5 2Z"/><line x1="8" y1="7" x2="16" y2="7"/><line x1="8" y1="11" x2="13" y2="11"/></svg>
              <template #title>知识库</template>
            </el-menu-item>
            <el-menu-item index="/templates">
              <svg class="menu-svg-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M12 20H21"/><path d="M16.5 3.5C17.33 2.67 18.67 2.67 19.5 3.5C20.33 4.33 20.33 5.67 19.5 6.5L7 19L3 20L4 16L16.5 3.5Z"/></svg>
              <template #title>提示词工作台</template>
            </el-menu-item>
          </el-menu>
        </div>

        <div class="menu-section">
          <div v-if="!isCollapsed" class="menu-section-title">政策与公告</div>
          <el-menu
            :default-active="activeMenu"
            router
            background-color="transparent"
            text-color="#8b9fc0"
            active-text-color="#ffffff"
            :collapse="isCollapsed"
            :collapse-transition="false"
            class="sidebar-menu"
          >
            <el-menu-item index="/policy">
              <svg class="menu-svg-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M14 2H6C4.9 2 4 2.9 4 4V20C4 21.1 4.9 22 6 22H18C19.1 22 20 21.1 20 20V8L14 2Z"/><polyline points="14 2 14 8 20 8"/><path d="M9 15L12 18L15 15"/></svg>
              <template #title>政策解读</template>
            </el-menu-item>
            <el-menu-item index="/announcements">
              <svg class="menu-svg-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M18 8A6 6 0 0 0 6 8C6 14 4 16 4 16H20C20 16 18 14 18 8Z"/><line x1="12" y1="2" x2="12" y2="0"/><path d="M10.3 20C10.6 21.1 11.2 22 12 22C12.8 22 13.4 21.1 13.7 20"/></svg>
              <template #title>公告中心</template>
            </el-menu-item>
          </el-menu>
        </div>

        <div class="menu-section">
          <div v-if="!isCollapsed" class="menu-section-title">直播管理</div>
          <el-menu
            :default-active="activeMenu"
            router
            background-color="transparent"
            text-color="#8b9fc0"
            active-text-color="#ffffff"
            :collapse="isCollapsed"
            :collapse-transition="false"
            class="sidebar-menu"
          >
            <el-menu-item index="/livestream">
              <svg class="menu-svg-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><polygon points="23 7 16 12 23 17 23 7"/><rect x="1" y="5" width="15" height="14" rx="2" ry="2"/></svg>
              <template #title>直播管理</template>
            </el-menu-item>
          </el-menu>
        </div>

        <div class="menu-section">
          <div v-if="!isCollapsed" class="menu-section-title">配置管理</div>
          <el-menu
            :default-active="activeMenu"
            router
            background-color="transparent"
            text-color="#8b9fc0"
            active-text-color="#ffffff"
            :collapse="isCollapsed"
            :collapse-transition="false"
            class="sidebar-menu"
          >
            <el-menu-item v-if="userStore.userInfo?.role === 'admin'" index="/settings">
              <svg class="menu-svg-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 0 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-4 0v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 0 1-2.83-2.83l.06-.06A1.65 1.65 0 0 0 4.68 15a1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1 0-4h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 0 1 2.83-2.83l.06.06A1.65 1.65 0 0 0 9 4.68a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 0 1 2.83 2.83l-.06.06A1.65 1.65 0 0 0 19.4 9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1Z"/></svg>
              <template #title>系统设置</template>
            </el-menu-item>
            <el-menu-item index="/account">
              <svg class="menu-svg-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M20 21V19C20 16.79 18.21 15 16 15H8C5.79 15 4 16.79 4 19V21"/><circle cx="12" cy="7" r="4"/></svg>
              <template #title>账号管理</template>
            </el-menu-item>
          </el-menu>
        </div>
      </div>

      <div class="sidebar-footer" @click="isCollapsed = !isCollapsed">
        <svg class="collapse-icon" :class="{ 'is-collapsed': isCollapsed }" width="18" height="18" viewBox="0 0 18 18" fill="none">
          <path d="M11 4L6 9L11 14" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>
        </svg>
        <span v-if="!isCollapsed" class="collapse-text">收起侧栏</span>
      </div>
    </aside>

    <el-container>
      <el-header class="header">
        <div class="header-left">
          <el-breadcrumb separator="/">
            <el-breadcrumb-item :to="{ path: '/' }">首页</el-breadcrumb-item>
            <el-breadcrumb-item v-if="$route.meta.title">{{ $route.meta.title }}</el-breadcrumb-item>
          </el-breadcrumb>
        </div>
        <div class="header-right">
          <el-dropdown trigger="click" @command="handleCommand">
            <span class="user-info">
              <el-avatar :size="32" :src="userStore.userInfo?.avatar || undefined" :style="{ background: !userStore.userInfo?.avatar ? (userStore.userInfo?.role === 'admin' ? 'linear-gradient(135deg, #1677ff, #4096ff)' : 'linear-gradient(135deg, #43e97b, #38f9d7)') : undefined }">
                {{ (userStore.userInfo?.username || 'U')[0].toUpperCase() }}
              </el-avatar>
              <span class="username">{{ userStore.userInfo?.username || '用户' }}</span>
              <svg width="12" height="12" viewBox="0 0 12 12" fill="none" style="margin-left:2px"><path d="M3 4.5L6 7.5L9 4.5" stroke="#909399" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg>
            </span>
            <template #dropdown>
              <div class="account-panel">
                <div class="account-info">
                  <div class="account-avatar-row">
                    <el-avatar :size="48" :src="userStore.userInfo?.avatar || undefined" :style="{ background: !userStore.userInfo?.avatar ? (userStore.userInfo?.role === 'admin' ? 'linear-gradient(135deg, #1677ff, #4096ff)' : 'linear-gradient(135deg, #43e97b, #38f9d7)') : undefined }">
                      {{ (userStore.userInfo?.username || 'U')[0].toUpperCase() }}
                    </el-avatar>
                    <div class="account-detail">
                      <strong>{{ userStore.userInfo?.username || '用户' }}</strong>
                      <span class="account-role">
                        <svg v-if="userStore.userInfo?.role === 'admin'" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#E6A23C" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="vertical-align:-2px"><polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/></svg>
                        {{ userStore.userInfo?.role === 'admin' ? '管理员' : '普通用户' }}
                        <el-tag v-if="userStore.userInfo?.is_trial" size="small" type="warning" effect="light" style="margin-left: 4px;">体验账号</el-tag>
                      </span>
                    </div>
                  </div>
                  <div v-if="userStore.userInfo?.is_trial && userStore.userInfo?.expire_at" class="account-expire">
                    <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="#E6A23C" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="vertical-align:-1px"><circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/></svg>
                    到期：{{ formatExpire(userStore.userInfo.expire_at) }}
                  </div>
                </div>

                <el-divider style="margin: 8px 0;" />

                <div class="account-menu">
                  <div class="menu-item" @click.stop="router.push('/account')">
                    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M20 21V19C20 16.79 18.21 15 16 15H8C5.79 15 4 16.79 4 19V21"/><circle cx="12" cy="7" r="4"/></svg>
                    <span>账号管理</span>
                  </div>
                  <el-divider style="margin: 6px 0;" />
                  <div class="menu-item menu-logout" @click.stop="handleLogout">
                    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M9 21H5C3.9 21 3 20.1 3 19V5C3 3.9 3.9 3 5 3H9"/><polyline points="16 17 21 12 16 7"/><line x1="21" y1="12" x2="9" y2="12"/></svg>
                    <span>退出登录</span>
                  </div>
                </div>
              </div>
            </template>
          </el-dropdown>
        </div>
      </el-header>

      <el-main class="main-content">
        <router-view />
      </el-main>
    </el-container>
    <SmartAssistant />
  </el-container>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import SmartAssistant from '@/components/SmartAssistant.vue'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()
const isCollapsed = ref(false)

const activeMenu = computed(() => {
  return route.path
})

function formatExpire(dateStr: string): string {
  const d = new Date(dateStr)
  const pad = (n: number) => String(n).padStart(2, '0')
  return d.getFullYear() + '-' + pad(d.getMonth() + 1) + '-' + pad(d.getDate()) + ' ' + pad(d.getHours()) + ':' + pad(d.getMinutes())
}

function handleLogout() {
  userStore.logout()
  router.push('/login')
}
</script>

<style scoped>
.main-layout {
  height: 100vh;
}

.sidebar {
  background: var(--sidebar-bg);
  overflow-y: auto;
  overflow-x: hidden;
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', sans-serif;
  box-shadow: 2px 0 16px rgba(0, 0, 0, 0.2);
  transition: var(--transition-sidebar);
  position: relative;
  display: flex;
  flex-direction: column;
}

.sidebar::-webkit-scrollbar {
  width: 0;
}

.logo-area {
  height: 60px;
  display: flex;
  align-items: center;
  padding: 0 16px;
  gap: 10px;
  background: rgba(255, 255, 255, 0.04);
  border-bottom: 1px solid rgba(255, 255, 255, 0.08);
  flex-shrink: 0;
  overflow: hidden;
}

.sidebar-collapsed .logo-area {
  justify-content: center;
  padding: 0;
}

.logo-icon {
  width: 36px;
  height: 36px;
  flex-shrink: 0;
}

.logo-icon svg {
  width: 100%;
  height: 100%;
}

.logo-text {
  color: #fff;
  font-size: 17px;
  font-weight: 700;
  letter-spacing: 2px;
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'PingFang SC', sans-serif;
  white-space: nowrap;
  overflow: hidden;
}

.fade-text-enter-active,
.fade-text-leave-active {
  transition: opacity 0.2s ease, transform 0.2s ease;
}
.fade-text-enter-from,
.fade-text-leave-to {
  opacity: 0;
  transform: translateX(-8px);
}

.sidebar-footer {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 12px 16px;
  border-top: 1px solid rgba(255, 255, 255, 0.08);
  cursor: pointer;
  color: rgba(255, 255, 255, 0.35);
  transition: all 0.2s ease;
  flex-shrink: 0;
}

.sidebar-footer:hover {
  color: rgba(255, 255, 255, 0.7);
  background: rgba(255, 255, 255, 0.04);
}

.sidebar-collapsed .sidebar-footer {
  justify-content: center;
  padding: 12px 0;
}

.collapse-icon {
  flex-shrink: 0;
  transition: transform 0.3s ease;
}

.collapse-icon.is-collapsed {
  transform: rotate(180deg);
}

.collapse-text {
  font-size: 12px;
  white-space: nowrap;
}

.menu-container {
  padding: 8px 0;
  display: flex;
  flex-direction: column;
  gap: 2px;
  flex: 1;
  overflow-y: auto;
}

.menu-section {
  margin-bottom: 4px;
}

.menu-section-spacer {
  flex: 1;
}

.menu-section-title {
  padding: 10px 20px 6px;
  font-size: 11px;
  color: rgba(255, 255, 255, 0.3);
  font-weight: 700;
  letter-spacing: 1px;
  text-transform: uppercase;
  white-space: nowrap;
  overflow: hidden;
}

.sidebar-menu {
  border-right: none !important;
  background: transparent !important;
}

.sidebar-menu :deep(.el-menu-item) {
  height: 42px;
  line-height: 42px;
  font-size: 13px;
  font-weight: 500;
  margin: 2px 8px;
  border-radius: 10px;
  transition: all 0.2s ease;
  color: #8b9fc0;
  padding: 0 12px !important;
}

.sidebar-menu :deep(.el-menu-item .el-tooltip) {
  padding: 0 !important;
}

.sidebar-menu :deep(.el-menu-item:hover) {
  background: rgba(255, 255, 255, 0.06) !important;
  color: #c8d8ec !important;
}

.sidebar-menu :deep(.el-menu-item.is-active) {
  background: linear-gradient(135deg, rgba(22, 119, 255, 0.9) 0%, rgba(64, 150, 255, 0.85) 100%) !important;
  color: #fff !important;
  box-shadow: 0 4px 16px rgba(22, 119, 255, 0.35);
}

.menu-svg-icon {
  width: 20px;
  height: 20px;
  flex-shrink: 0;
  margin-right: 10px;
}

.sidebar-collapsed .menu-svg-icon {
  margin-right: 0;
}

.sidebar-collapsed .menu-section-title {
  display: none;
}

.header {
  background: var(--header-bg);
  box-shadow: 0 2px 12px rgba(0, 82, 217, 0.08);
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 20px;
  height: 60px;
  border-bottom: 1px solid rgba(22, 119, 255, 0.08);
}

.header-right {
  display: flex;
  align-items: center;
}

.user-info {
  display: flex;
  align-items: center;
  gap: 8px;
  cursor: pointer;
  color: #333;
}

.username {
  font-size: 14px;
}

.main-content {
  background: transparent;
  padding: 16px;
  overflow-y: auto;
}

.account-panel {
  width: 260px;
  padding: 0 !important;
  border-radius: 12px;
  overflow: hidden;
  box-shadow: 0 6px 24px rgba(0, 0, 0, 0.12), 0 1px 4px rgba(0, 0, 0, 0.06);
}
.account-info {
  padding: 16px 16px 10px;
  background: linear-gradient(135deg, #f0f5ff 0%, #fff 100%);
}
.account-avatar-row {
  display: flex; align-items: center; gap: 12px;
}
.account-detail { display: flex; flex-direction: column; gap: 2px; }
.account-detail strong { font-size: 15px; color: #1a1a2e; }
.account-role { font-size: 12px; color: #666; display: flex; align-items: center; gap: 2px; }
.account-expire {
  margin-top: 8px;
  font-size: 11px; color: #E6A23C;
  text-align: center;
  padding: 4px 0;
  border-top: 1px dashed #e4e7ed;
  display: flex; align-items: center; justify-content: center; gap: 4px;
}

.account-menu { padding: 4px 0; }
.menu-item {
  display: flex; align-items: center; gap: 8px;
  padding: 9px 16px;
  cursor: pointer;
  font-size: 13px;
  color: #555;
  transition: all 0.15s ease;
}
.menu-item:hover { background: #f5f7fa; color: #409EFF; }
.menu-logout:hover { background: #fef0f0; color: #F56C6C; }
</style>
