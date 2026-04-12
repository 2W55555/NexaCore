<template>
  <router-view />
</template>

<script setup lang="ts">
import { onMounted, onUnmounted } from 'vue'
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
.app {
  min-height: 100vh;
}
</style>
