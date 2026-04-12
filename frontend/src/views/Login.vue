<template>
  <div class="login-container">
    <div class="login-bg-shapes">
      <div class="shape shape-1"></div>
      <div class="shape shape-2"></div>
      <div class="shape shape-3"></div>
      <div class="shape shape-4"></div>
    </div>
    <div class="bg-grid"></div>

    <div class="login-left">
      <div class="brand-area">
        <div class="brand-logo">
          <svg viewBox="0 0 48 48" xmlns="http://www.w3.org/2000/svg">
            <rect width="48" height="48" rx="12" fill="rgba(22,119,255,0.15)"/>
            <path d="M14 32c4-6 10-12 18-14s14-2 20 4c-3 3-8 5-12 4M22 38c3-2 6-4 10-3 1 1 3 3 5 2M34 16c-3-1-6-3-9-1 1 2 3 4 5 3" stroke="#1677ff" stroke-width="2.5" fill="none" stroke-linecap="round"/>
          </svg>
        </div>
        <h1>NexaCore</h1>
        <p>AI驱动的短视频脚本创作平台</p>
      </div>
      <div class="feature-list">
        <div class="feature-item">
          <div class="feature-icon">
            <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M12 2L15.09 8.26L22 9.27L17 14.14L18.18 21.02L12 17.77L5.82 21.02L7 14.14L2 9.27L8.91 8.26L12 2Z"/></svg>
          </div>
          <div class="feature-text">
            <strong>智能脚本生成</strong>
            <span>AI一键生成专业视频脚本</span>
          </div>
        </div>
        <div class="feature-item">
          <div class="feature-icon">
            <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/><path d="M6.5 2H20V22H6.5A2.5 2.5 0 0 1 4 19.5V4.5A2.5 2.5 0 0 1 6.5 2Z"/></svg>
          </div>
          <div class="feature-text">
            <strong>知识库管理</strong>
            <span>车型知识与话术智能管理</span>
          </div>
        </div>
        <div class="feature-item">
          <div class="feature-icon">
            <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><polygon points="23 7 16 12 23 17 23 7"/><rect x="1" y="5" width="15" height="14" rx="2" ry="2"/></svg>
          </div>
          <div class="feature-text">
            <strong>直播复盘分析</strong>
            <span>直播间数据智能分析优化</span>
          </div>
        </div>
      </div>
    </div>

    <div class="login-right">
      <div class="login-card">
        <div class="login-header">
          <h2>{{ activeTab === 'login' ? '欢迎回来' : '创建账号' }}</h2>
          <p>{{ activeTab === 'login' ? '登录以继续使用工作台' : '注册一个新的账号' }}</p>
        </div>

        <el-tabs v-model="activeTab" class="login-tabs" stretch>
          <el-tab-pane label="登录" name="login">
            <el-form ref="loginFormRef" :model="loginForm" :rules="loginRules">
              <el-form-item prop="username">
                <el-input
                  v-model="loginForm.username"
                  placeholder="请输入用户名"
                  size="large"
                  :prefix-icon="UserIcon"
                />
              </el-form-item>
              <el-form-item prop="password">
                <el-input
                  v-model="loginForm.password"
                  type="password"
                  placeholder="请输入密码"
                  size="large"
                  :prefix-icon="LockIcon"
                  @keyup.enter="handleLogin"
                />
              </el-form-item>
              <el-form-item>
                <el-button
                  type="primary"
                  size="large"
                  style="width: 100%"
                  :loading="loading"
                  @click="handleLogin"
                >
                  登 录
                </el-button>
              </el-form-item>
            </el-form>
          </el-tab-pane>

          <el-tab-pane label="注册" name="register">
            <el-form ref="registerFormRef" :model="registerForm" :rules="registerRules">
              <el-form-item prop="username">
                <el-input
                  v-model="registerForm.username"
                  placeholder="请设置用户名（3-50位）"
                  size="large"
                  :prefix-icon="UserIcon"
                />
              </el-form-item>
              <el-form-item prop="password">
                <el-input
                  v-model="registerForm.password"
                  type="password"
                  placeholder="请设置密码（至少6位）"
                  size="large"
                  :prefix-icon="LockIcon"
                />
              </el-form-item>
              <el-form-item prop="confirmPassword">
                <el-input
                  v-model="registerForm.confirmPassword"
                  type="password"
                  placeholder="请确认密码"
                  size="large"
                  :prefix-icon="LockIcon"
                  @keyup.enter="handleRegister"
                />
              </el-form-item>
              <el-form-item>
                <el-button
                  type="primary"
                  size="large"
                  style="width: 100%"
                  :loading="loading"
                  @click="handleRegister"
                >
                  注 册
                </el-button>
              </el-form-item>
            </el-form>
          </el-tab-pane>
        </el-tabs>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, h } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import { ElMessage } from 'element-plus'
import type { FormInstance, FormRules } from 'element-plus'

const UserIcon = () => h('svg', { width: 18, height: 18, viewBox: '0 0 24 24', fill: 'none', stroke: 'currentColor', 'stroke-width': 1.8, 'stroke-linecap': 'round', 'stroke-linejoin': 'round' }, [
  h('path', { d: 'M20 21V19C20 16.79 18.21 15 16 15H8C5.79 15 4 16.79 4 19V21' }),
  h('circle', { cx: '12', cy: '7', r: '4' })
])

const LockIcon = () => h('svg', { width: 18, height: 18, viewBox: '0 0 24 24', fill: 'none', stroke: 'currentColor', 'stroke-width': 1.8, 'stroke-linecap': 'round', 'stroke-linejoin': 'round' }, [
  h('rect', { x: '3', y: '11', width: '18', height: '11', rx: '2', ry: '2' }),
  h('path', { d: 'M7 11V7C7 4.24 9.24 2 12 2S17 4.24 17 7V11' })
])

const router = useRouter()
const userStore = useUserStore()
const activeTab = ref('login')
const loading = ref(false)
const loginFormRef = ref<FormInstance>()
const registerFormRef = ref<FormInstance>()

const loginForm = reactive({
  username: '',
  password: ''
})

const registerForm = reactive({
  username: '',
  password: '',
  confirmPassword: ''
})

const validateConfirmPass = (_rule: any, value: string, callback: any) => {
  if (value !== registerForm.password) {
    callback(new Error('两次输入的密码不一致'))
  } else {
    callback()
  }
}

const loginRules: FormRules = {
  username: [{ required: true, message: '请输入用户名', trigger: 'blur' }],
  password: [{ required: true, message: '请输入密码', trigger: 'blur' }]
}

const registerRules: FormRules = {
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' },
    { min: 3, max: 50, message: '用户名长度为3-50位', trigger: 'blur' }
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, message: '密码至少6位', trigger: 'blur' }
  ],
  confirmPassword: [
    { required: true, message: '请确认密码', trigger: 'blur' },
    { validator: validateConfirmPass, trigger: 'blur' }
  ]
}

async function handleLogin() {
  if (!loginFormRef.value) return
  await loginFormRef.value.validate(async (valid) => {
    if (!valid) return
    loading.value = true
    try {
      await userStore.login(loginForm.username, loginForm.password)
      ElMessage.success('登录成功')
      router.push('/')
    } catch (e: any) {
      console.error(e)
    } finally {
      loading.value = false
    }
  })
}

async function handleRegister() {
  if (!registerFormRef.value) return
  await registerFormRef.value.validate(async (valid) => {
    if (!valid) return
    loading.value = true
    try {
      await userStore.register(registerForm.username, registerForm.password)
      ElMessage.success('注册成功，请登录')
      activeTab.value = 'login'
      loginForm.username = registerForm.username
      loginForm.password = ''
    } catch (e: any) {
      console.error(e)
    } finally {
      loading.value = false
    }
  })
}
</script>

<style scoped>
.login-container {
  min-height: 100vh;
  display: flex;
  position: relative;
  overflow: hidden;
  background: linear-gradient(135deg, #f0f7ff 0%, #e8f4ff 50%, #f5f9ff 100%);
}

.login-bg-shapes {
  position: absolute;
  inset: 0;
  pointer-events: none;
  z-index: 0;
}

.shape {
  position: absolute;
  border-radius: 50%;
  filter: blur(80px);
  opacity: 0.5;
}

.shape-1 {
  width: 600px;
  height: 600px;
  top: -200px;
  left: -100px;
  background: radial-gradient(circle, rgba(22, 119, 255, 0.15) 0%, transparent 70%);
  animation: float1 20s ease-in-out infinite alternate;
}

.shape-2 {
  width: 500px;
  height: 500px;
  bottom: -150px;
  right: -100px;
  background: radial-gradient(circle, rgba(64, 150, 255, 0.12) 0%, transparent 70%);
  animation: float2 18s ease-in-out infinite alternate;
}

.shape-3 {
  width: 300px;
  height: 300px;
  top: 50%;
  left: 40%;
  background: radial-gradient(circle, rgba(67, 233, 123, 0.08) 0%, transparent 70%);
  animation: float3 22s ease-in-out infinite alternate;
}

.shape-4 {
  width: 200px;
  height: 200px;
  bottom: 20%;
  left: 20%;
  background: radial-gradient(circle, rgba(138, 100, 255, 0.1) 0%, transparent 70%);
  animation: float1 16s ease-in-out infinite alternate-reverse;
}

@keyframes float1 {
  0% { transform: translate(0, 0) scale(1); }
  100% { transform: translate(40px, 30px) scale(1.1); }
}

@keyframes float2 {
  0% { transform: translate(0, 0) scale(1); }
  100% { transform: translate(-30px, -40px) scale(1.05); }
}

@keyframes float3 {
  0% { transform: translate(0, 0) scale(1); }
  100% { transform: translate(20px, -20px) scale(0.95); }
}

.bg-grid {
  position: absolute;
  inset: 0;
  background-image:
    linear-gradient(rgba(22, 119, 255, 0.04) 1px, transparent 1px),
    linear-gradient(90deg, rgba(22, 119, 255, 0.04) 1px, transparent 1px);
  background-size: 40px 40px;
  z-index: 0;
  mask-image: radial-gradient(ellipse at center, black 30%, transparent 70%);
  -webkit-mask-image: radial-gradient(ellipse at center, black 30%, transparent 70%);
}

.login-left {
  flex: 1;
  display: flex;
  flex-direction: column;
  justify-content: center;
  padding: 60px 80px;
  position: relative;
  z-index: 1;
}

.brand-area {
  margin-bottom: 48px;
}

.brand-logo {
  width: 56px;
  height: 56px;
  margin-bottom: 20px;
}

.brand-logo svg {
  width: 100%;
  height: 100%;
}

.brand-area h1 {
  font-size: 36px;
  font-weight: 800;
  color: #1a1a2e;
  margin: 0 0 8px;
  letter-spacing: 1px;
}

.brand-area p {
  font-size: 16px;
  color: #6a7280;
  margin: 0;
}

.feature-list {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.feature-item {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 16px 20px;
  background: rgba(255, 255, 255, 0.7);
  border: 1px solid rgba(22, 119, 255, 0.1);
  border-radius: 14px;
  backdrop-filter: blur(10px);
  transition: all 0.25s ease;
}

.feature-item:hover {
  background: rgba(255, 255, 255, 0.9);
  border-color: rgba(22, 119, 255, 0.2);
  transform: translateX(4px);
  box-shadow: 0 4px 16px rgba(22, 119, 255, 0.08);
}

.feature-icon {
  width: 44px;
  height: 44px;
  border-radius: 12px;
  background: linear-gradient(135deg, #f0f7ff 0%, #e6f2ff 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  color: #1677ff;
  flex-shrink: 0;
}

.feature-text {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.feature-text strong {
  font-size: 15px;
  color: #1a1a2e;
  font-weight: 700;
}

.feature-text span {
  font-size: 13px;
  color: #6a7280;
}

.login-right {
  width: 480px;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 40px;
  position: relative;
  z-index: 1;
}

.login-card {
  width: 100%;
  max-width: 400px;
  padding: 40px 36px;
  background: rgba(255, 255, 255, 0.85);
  border-radius: 20px;
  box-shadow:
    0 8px 32px rgba(0, 82, 217, 0.08),
    0 1px 0 rgba(255, 255, 255, 0.8) inset;
  backdrop-filter: blur(20px);
  border: 1px solid rgba(22, 119, 255, 0.1);
}

.login-header {
  margin-bottom: 28px;
}

.login-header h2 {
  font-size: 24px;
  font-weight: 800;
  color: #1a1a2e;
  margin: 0 0 6px;
}

.login-header p {
  font-size: 14px;
  color: #6a7280;
  margin: 0;
}

.login-tabs {
  margin-top: 8px;
}

.login-tabs :deep(.el-tabs__item) {
  color: #6a7280;
  font-weight: 600;
  font-size: 14px;
}

.login-tabs :deep(.el-tabs__item.is-active) {
  color: #1677ff;
}

.login-tabs :deep(.el-tabs__active-bar) {
  background: linear-gradient(135deg, #1677ff 0%, #4096ff 100%);
  border-radius: 2px;
}

.login-tabs :deep(.el-input__wrapper) {
  border-radius: 10px;
  box-shadow: 0 0 0 1px rgba(22, 119, 255, 0.15) inset;
  transition: all 0.2s ease;
}

.login-tabs :deep(.el-input__wrapper:hover) {
  box-shadow: 0 0 0 1px rgba(22, 119, 255, 0.3) inset;
}

.login-tabs :deep(.el-input__wrapper.is-focus) {
  box-shadow: 0 0 0 1px #1677ff inset, 0 0 0 3px rgba(22, 119, 255, 0.1) !important;
}

.login-tabs :deep(.el-button--primary) {
  background: linear-gradient(135deg, #1677ff 0%, #4096ff 100%);
  border: none;
  border-radius: 10px;
  font-weight: 700;
  font-size: 15px;
  height: 44px;
  box-shadow: 0 4px 14px rgba(22, 119, 255, 0.3);
  transition: all 0.2s ease;
}

.login-tabs :deep(.el-button--primary:hover) {
  background: linear-gradient(135deg, #0050b3 0%, #1677ff 100%);
  box-shadow: 0 6px 20px rgba(22, 119, 255, 0.4);
  transform: translateY(-1px);
}

@media (max-width: 900px) {
  .login-container {
    flex-direction: column;
  }

  .login-left {
    padding: 40px 24px;
    align-items: center;
    text-align: center;
  }

  .brand-area h1 {
    font-size: 28px;
  }

  .feature-list {
    display: none;
  }

  .login-right {
    width: 100%;
    padding: 0 24px 40px;
  }
}
</style>
