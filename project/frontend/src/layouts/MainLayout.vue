<template>
  <el-container class="main-layout">
    <el-aside width="200px" class="sidebar">
      <div class="logo-area">
        <img src="@/assets/logo.svg" alt="Logo" class="logo-img" />
        <span class="logo-text">智能管理系统</span>
      </div>
      <el-menu
        :default-active="activeMenu"
        router
        background-color="#001529"
        text-color="#ffffffa6"
        active-text-color="#409EFF"
      >
        <el-menu-item index="/">
          <span>📊</span>
          <span>工作台</span>
        </el-menu-item>
        <el-menu-item index="/policy">
          <span>📋</span>
          <span>政策解读</span>
        </el-menu-item>
        <el-menu-item index="/announcements">
          <span>📢</span>
          <span>公告中心</span>
        </el-menu-item>
        <el-menu-item index="/generate">
          <span>✨</span>
          <span>脚本生成器</span>
        </el-menu-item>
        <el-menu-item index="/scripts">
          <span>📄</span>
          <span>脚本库</span>
        </el-menu-item>
        <el-menu-item index="/knowledge">
          <span>📒</span>
          <span>知识库</span>
        </el-menu-item>
        <el-menu-item index="/templates">
          <span>✏️</span>
          <span>提示词工作台</span>
        </el-menu-item>
        <el-menu-item index="/livestream">
          <span>🎥</span>
          <span>直播管理</span>
        </el-menu-item>
        <el-menu-item index="/settings">
          <span>⚙️</span>
          <span>系统设置</span>
        </el-menu-item>
        <el-menu-item index="/account">
          <span>👤</span>
          <span>账号管理</span>
        </el-menu-item>
      </el-menu>
    </el-aside>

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
              <el-avatar :size="32" :src="userStore.userInfo?.avatar || undefined">
                {{ (userStore.userInfo?.username || 'U')[0].toUpperCase() }}
              </el-avatar>
              <span class="username">{{ userStore.userInfo?.username || '用户' }}</span>
              <span style="font-size: 10px; color: #909399;">▼</span>
            </span>
            <template #dropdown>
              <div class="account-panel">
                <div class="account-info">
                  <div class="account-avatar-row">
                    <el-avatar :size="48" :src="userStore.userInfo?.avatar || undefined" :style="{ background: !userStore.userInfo?.avatar ? (userStore.userInfo?.role === 'admin' ? '#67C23A' : '#409EFF') : undefined }">
                      {{ (userStore.userInfo?.username || 'U')[0].toUpperCase() }}
                    </el-avatar>
                    <div class="account-detail">
                      <strong>{{ userStore.userInfo?.username || '用户' }}</strong>
                      <span class="account-role">
                        {{ userStore.userInfo?.role === 'admin' ? '👑 管理员' : '👤 普通用户' }}
                        <el-tag v-if="userStore.userInfo?.is_trial" size="small" type="warning" effect="light" style="margin-left: 4px;">体验账号</el-tag>
                      </span>
                    </div>
                  </div>
                  <div v-if="userStore.userInfo?.is_trial && userStore.userInfo?.expire_at" class="account-expire">
                    ⏰ 到期时间：{{ formatExpire(userStore.userInfo.expire_at) }}
                  </div>
                </div>

                <el-divider style="margin: 8px 0;" />

                <div class="account-menu">
                  <div class="menu-item" @click.stop="router.push('/account')">
                    <span>👤</span><span>账号管理</span>
                  </div>
                  <el-divider style="margin: 6px 0;" />
                  <div class="menu-item menu-logout" @click.stop="handleLogout">
                    <span>🚪</span><span>退出登录</span>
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
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import SmartAssistant from '@/components/SmartAssistant.vue'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()

const activeMenu = computed(() => {
  return route.path
})

const isAdmin = computed(() => userStore.userInfo?.role === 'admin')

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
  background-color: #001529;
  overflow-y: auto;
  font-family: 'Microsoft YaHei', 'SimHei', 'PingFang SC', 'Helvetica Neue', sans-serif;
}

.sidebar :deep(.el-menu-item) {
  height: 44px;
  line-height: 44px;
  font-size: 16px;
  font-family: 'Microsoft YaHei', 'SimHei', 'PingFang SC', sans-serif;
}

.logo-area {
  height: 50px;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  border-bottom: 1px solid #ffffff1a;
}

.logo-icon {
  font-size: 24px;
}

.logo-img {
  width: 32px;
  height: 32px;
  flex-shrink: 0;
}

.logo-text {
  color: #fff;
  font-size: 18px;
  font-weight: 600;
  letter-spacing: 2px;
  font-family: 'Microsoft YaHei', 'SimHei', 'PingFang SC', sans-serif;
}

.header {
  background: #fff;
  box-shadow: 0 1px 4px rgba(0, 21, 41, 0.08);
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 16px;
  height: 50px;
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
  background-color: #f5f7fa;
  padding: 12px;
  overflow-y: auto;
}

/* ===== 账号下拉面板 ===== */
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
.account-role { font-size: 12px; color: #666; display: flex; align-items: center; }
.account-expire {
  margin-top: 8px;
  font-size: 11px; color: #E6A23C;
  text-align: center;
  padding: 4px 0;
  border-top: 1px dashed #e4e7ed;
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
