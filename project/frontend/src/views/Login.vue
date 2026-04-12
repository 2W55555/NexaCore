<template>
  <div class="login-container">
    <div class="bg-overlay"></div>
    <div class="bg-grid"></div>
    <div class="bg-aurora"></div>
    <div class="bg-particles">
      <span v-for="i in 50" :key="'p'+i" class="particle" :style="particleStyle(i)"></span>
      <span v-for="i in 8" :key="'o'+i" class="orb" :style="orbStyle(i)"></span>
    </div>

    <div class="login-card">
      <div class="login-header">
        <div class="logo-icon">🤖</div>
        <h1>智能管理系统</h1>
        <p>AI驱动的短视频脚本创作平台</p>
      </div>

      <el-tabs v-model="activeTab" class="login-tabs" stretch>
        <el-tab-pane label="登录" name="login">
          <el-form ref="loginFormRef" :model="loginForm" :rules="loginRules">
            <el-form-item prop="username">
              <el-input
                v-model="loginForm.username"
                placeholder="请输入用户名"
                size="large"
              />
            </el-form-item>
            <el-form-item prop="password">
              <el-input
                v-model="loginForm.password"
                type="password"
                placeholder="请输入密码"
                size="large"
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
              />
            </el-form-item>
            <el-form-item prop="password">
              <el-input
                v-model="registerForm.password"
                type="password"
                placeholder="请设置密码（至少6位）"
                size="large"
              />
            </el-form-item>
            <el-form-item prop="confirmPassword">
              <el-input
                v-model="registerForm.confirmPassword"
                type="password"
                placeholder="请确认密码"
                size="large"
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
</template>

<script setup lang="ts">
import { ref, reactive } from 'vue'
import type { CSSProperties } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import { ElMessage } from 'element-plus'
import type { FormInstance, FormRules } from 'element-plus'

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

const colors = ['rgba(64,158,255,0.9)', 'rgba(0,212,255,0.8)', 'rgba(138,100,255,0.85)', 'rgba(80,200,255,0.75)', 'rgba(160,120,255,0.7)']
function particleStyle(i: number): CSSProperties {
  const size = 1 + Math.random() * 3.5
  return {
    left: Math.random() * 100 + '%',
    top: Math.random() * 100 + '%',
    width: size + 'px',
    height: size + 'px',
    animationDelay: (Math.random() * 12) + 's',
    animationDuration: (8 + Math.random() * 16) + 's',
    background: colors[i % colors.length],
    boxShadow: `0 0 ${4+size*2}px ${colors[i % colors.length]}, 0 0 ${12+size*6}px ${colors[i % colors.length].replace('0.9','0.3').replace('0.8','0.25').replace('0.85','0.28').replace('0.75','0.22').replace('0.7','0.2')}`,
    opacity: String(0.5 + Math.random() * 0.5)
  } as CSSProperties
}

function orbStyle(i: number): CSSProperties {
  const size = 40 + Math.random() * 120
  return {
    left: (10 + Math.random() * 80) + '%',
    top: (10 + Math.random() * 80) + '%',
    width: size + 'px',
    height: size + 'px',
    animationDelay: (Math.random() * 8) + 's',
    animationDuration: (12 + Math.random() * 20) + 's',
    background: `radial-gradient(circle, ${colors[(i*2)%colors.length]} 0%, transparent 70%)`
  } as CSSProperties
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
  align-items: center;
  justify-content: center;
  position: relative;
  overflow: hidden;
  background: #0a0e27;
}

.bg-overlay {
  position: absolute; inset: 0;
  background:
    radial-gradient(ellipse at 20% 50%, rgba(56, 89, 255, 0.2) 0%, transparent 55%),
    radial-gradient(ellipse at 80% 30%, rgba(138, 45, 200, 0.16) 0%, transparent 50%),
    radial-gradient(ellipse at 50% 80%, rgba(0, 212, 255, 0.12) 0%, transparent 48%),
    radial-gradient(ellipse at 70% 70%, rgba(64, 158, 255, 0.1) 0%, transparent 45%),
    linear-gradient(180deg, #0a0e27 0%, #111a3d 35%, #0d1235 65%, #080c24 100%);
  z-index: 1;
}

.bg-grid {
  position: absolute; inset: 0;
  background-image:
    linear-gradient(rgba(56, 89, 255, 0.06) 1px, transparent 1px),
    linear-gradient(90deg, rgba(56, 89, 255, 0.06) 1px, transparent 1px);
  background-size: 40px 40px;
  z-index: 2;
  mask-image: radial-gradient(ellipse at center, black 25%, transparent 75%);
  -webkit-mask-image: radial-gradient(ellipse at center, black 25%, transparent 75%);
}

.bg-aurora {
  position: absolute; inset: 0; z-index: 2; pointer-events: none;
  overflow: hidden;
}
.bg-aurora::before,
.bg-aurora::after {
  content: '';
  position: absolute;
  width: 150vw; height: 150vh;
  left: -25vw; top: -25vh;
  border-radius: 50%;
  filter: blur(60px);
  opacity: 0.4;
}
.bg-aurora::before {
  background: conic-gradient(from 180deg at 40% 30%, rgba(56,89,255,0.5), rgba(138,45,200,0.3), rgba(0,212,255,0.3), rgba(56,89,255,0.5));
  animation: aurora-rotate 18s ease-in-out infinite alternate;
}
.bg-aurora::after {
  background: conic-gradient(from 0deg at 60% 70%, rgba(0,212,255,0.35), rgba(160,120,255,0.3), rgba(64,158,255,0.35), rgba(0,212,255,0.35));
  animation: aurora-rotate-rev 22s ease-in-out infinite alternate;
}

@keyframes aurora-rotate {
  0% { transform: translate(-10%, -5%) rotate(0deg); }
  100% { transform: translate(8%, 6%) rotate(30deg); }
}
@keyframes aurora-rotate-rev {
  0% { transform: translate(6%, 8%) rotate(0deg); }
  100% { transform: translate(-12%, -7%) rotate(-24deg); }
}

.bg-particles {
  position: absolute; inset: 0; z-index: 2; pointer-events: none;
}
.particle {
  position: absolute; border-radius: 50%;
  animation: float-up linear infinite;
}
@keyframes float-up {
  0% { transform: translateY(0) scale(1); opacity: 0; }
  10% { opacity: 0.9; }
  80% { opacity: 0.7; }
  100% { transform: translateY(-110vh) scale(0.4); opacity: 0; }
}

.orb {
  position: absolute; border-radius: 50%;
  animation: orb-rise linear infinite;
}
@keyframes orb-rise {
  0% { transform: translateY(0) scale(0.6) translateX(0); opacity: 0; }
  15% { opacity: 0.5; }
  40% { transform: translateY(-30vh) scale(1.1) translateX(15px); opacity: 0.35; }
  70% { transform: translateY(-65vh) scale(0.85) translateX(-10px); opacity: 0.2; }
  100% { transform: translateY(-110vh) scale(0.4) translateX(5px); opacity: 0; }
}

.login-card {
  width: 420px;
  padding: 40px;
  background: rgba(15, 23, 52, 0.88);
  border-radius: 16px;
  box-shadow:
    0 25px 60px rgba(0, 0, 0, 0.4),
    0 0 80px rgba(56, 89, 255, 0.06),
    inset 0 1px 0 rgba(255, 255, 255, 0.05);
  backdrop-filter: blur(20px);
  border: 1px solid rgba(56, 89, 255, 0.15);
  position: relative;
  z-index: 10;
}

.login-header {
  text-align: center;
  margin-bottom: 28px;
}

.logo-icon {
  font-size: 44px;
  margin-bottom: 10px;
  filter: drop-shadow(0 0 12px rgba(64, 158, 255, 0.4));
}

.login-header h1 {
  font-size: 22px;
  margin: 0 0 8px;
  color: #e8ecf4;
  letter-spacing: 2px;
  text-shadow: 0 0 20px rgba(64, 158, 255, 0.3);
}

.login-header p {
  font-size: 13px;
  color: #7b8ab8;
  margin: 0;
}

.login-tabs {
  margin-top: 10px;
}
.login-tabs :deep(.el-tabs__item) {
  color: #7b8ab8;
}
.login-tabs :deep(.el-tabs__item.is-active) {
  color: #409EFF;
}
.login-tabs :deep(.el-tabs__active-bar) {
  background: #409EFF;
}
</style>
