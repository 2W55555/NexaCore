<template>
  <router-view />
</template>

<script setup lang="ts">
import { onMounted, onUnmounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import { ElMessage } from 'element-plus'

const userStore = useUserStore()
const router = useRouter()
let checkTimer: ReturnType<typeof setInterval> | null = null

function checkTrialExpired() {
  const info = userStore.userInfo
  if (!info) return
  if (info.is_trial && info.expire_at) {
    const expireTime = new Date(info.expire_at).getTime()
    if (Date.now() >= expireTime) {
      ElMessage.warning('体验账号已到期，请续期或联系管理员')
      userStore.logout()
      router.push('/login')
    }
  }
}

onMounted(async () => {
  if (userStore.token && !userStore.userInfo) {
    try {
      await userStore.fetchProfile()
    } catch {
      // token 失效，已在 fetchProfile 中自动 logout
    }
  }
  checkTrialExpired()
  checkTimer = setInterval(checkTrialExpired, 60000)
})

onUnmounted(() => {
  if (checkTimer) clearInterval(checkTimer)
})
</script>

<style>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

body {
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'PingFang SC',
    'Hiragino Sans GB', 'Microsoft YaHei', sans-serif;
  background-color: #f5f7fa;
}

#app {
  min-height: 100vh;
}
</style>