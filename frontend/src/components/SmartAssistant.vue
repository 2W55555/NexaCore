<template>
  <div class="smart-assistant">
    <transition name="panel-fade">
      <div v-if="isOpen" class="chat-panel">
        <div class="panel-header">
          <div class="header-left">
            <span class="bot-avatar">🤖</span>
            <div>
              <strong>智能助手</strong>
              <span class="bot-status">在线</span>
            </div>
          </div>
          <el-icon class="close-btn" @click="isOpen = false"><Close /></el-icon>
        </div>

        <div class="panel-body" ref="msgContainer">
          <div v-for="(msg, idx) in messages" :key="idx" :class="['msg-row', msg.role]">
            <div v-if="msg.role === 'bot'" class="msg-avatar">🤖</div>
            <div class="msg-bubble" v-html="msg.content"></div>
            <div v-if="msg.role === 'user'" class="msg-avatar">👤</div>
          </div>
        </div>

        <div v-if="showQuickActions && messages.length <= 1" class="quick-actions">
          <div v-for="item in quickItems" :key="item.key" class="quick-btn" @click="sendQuick(item)">
            <span>{{ item.icon }}</span><span>{{ item.label }}</span>
          </div>
        </div>

        <div class="panel-footer">
          <el-input
            v-model="inputText"
            placeholder="输入您的问题..."
            @keyup.enter="sendMessage"
            clearable
          >
            <template #append>
              <el-button type="primary" @click="sendMessage" :loading="typing">
                发送
              </el-button>
            </template>
          </el-input>
        </div>
      </div>
    </transition>

    <transition name="float-bounce">
      <div v-if="!isOpen" class="float-btn" @click="toggleOpen">
        <div class="cute-bot">
          <div class="bot-head">
            <div class="bot-face">
              <div class="bot-eyes">
                <span class="eye left"></span>
                <span class="eye right"></span>
              </div>
              <div class="bot-mouth"></div>
              <div class="bot-blush left-blush"></div>
              <div class="bot-blush right-blush"></div>
            </div>
            <div class="bot-antenna">
              <div class="antenna-ball"></div>
            </div>
          </div>
          <div class="bot-body">
            <div class="bot-arm left-arm"></div>
            <div class="bot-arm right-arm"></div>
          </div>
        </div>
        <span class="btn-badge" v-if="!hasOpened"></span>
      </div>
    </transition>
  </div>
</template>

<script setup lang="ts">
import { ref, nextTick, watch } from 'vue'
import { Close } from '@element-plus/icons-vue'

const isOpen = ref(false)
const hasOpened = ref(false)
const inputText = ref('')
const typing = ref(false)
const showQuickActions = ref(true)
const msgContainer = ref<HTMLElement | null>(null)

interface Msg {
  role: 'bot' | 'user'
  content: string
}
const messages = ref<Msg[]>([
  {
    role: 'bot',
    content: `您好！我是<strong>智能助手</strong> 🤖<br/><br/>欢迎使用 <strong>4S店智能口播脚本生成系统</strong>！我可以帮您：<br/>✅ 了解平台功能和使用方法<br/>✅ 解答操作问题<br/>✅ 提供使用技巧<br/><br/>请选择下方快捷问题，或直接输入您的问题 👇`
  }
])

const quickItems = [
  { key: 'intro', icon: '🏠', label: '平台介绍' },
  { key: 'script', icon: '✨', label: '如何生成脚本' },
  { key: 'policy', icon: '📋', label: '政策解读用法' },
  { key: 'knowledge', icon: '📒', label: '知识库管理' },
  { key: 'setting', icon: '⚙️', label: 'AI配置设置' },
  { key: 'account', icon: '👤', label: '账号与权限' }
]

const qaMap: Record<string, string> = {
  intro: `<strong>📌 平台介绍</strong><br/><br/>
本系统是专为汽车4S店打造的<strong>智能口播脚本生成平台</strong>，核心功能包括：<br/><br/>
🔹 <strong>脚本生成器</strong> — 输入车型信息，AI自动生成专业口播文案<br/>
🔹 <strong>政策解读</strong> — 上传政策文件，智能解读并生成执行计划<br/>
🔹 <strong>知识库管理</strong> — 维护车型、品牌、卖点、促销等基础数据<br/>
🔹 <strong>提示词工作台</strong> — 自定义和管理AI提示词模板<br/>
🔹 <strong>脚本库</strong> — 查看、编辑、导出历史生成的脚本<br/><br/>
💡 <em>左侧菜单栏可快速切换各功能模块</em>`,

  script: `<strong>✨ 如何生成脚本</strong><br/><br/>
<strong>步骤如下：</strong><br/>
1️⃣ 进入 <strong>「脚本生成器」</strong> 页面<br/>
2️⃣ 选择/搜索目标<strong>车型</strong><br/>
3️⃣ 选择或自定义<strong>提示词模板</strong><br/>
4️⃣ 填写<strong>主题</strong>和变量信息（如促销活动等）<br/>
5️⃣ 点击 <strong>「生成脚本」</strong> 按钮<br/>
6️⃣ 等待AI生成（通常10-30秒）<br/>
7️⃣ 查看结果，可复制、收藏或导出<br/><br/>
⚠️ <em>首次使用前请先在「系统设置」中配置AI接口（API Key）</em>`,

  policy: `<strong>📋 政策解读功能</strong><br/><br/>
该功能可帮助您快速理解汽车行业政策文件：<br/><br/>
1️⃣ 进入 <strong>「政策解读」</strong> 页面<br/>
2️⃣ 上传政策文件（支持PDF、Word等格式）<br/>
3️⃣ 选择解读模板或使用默认模板<br/>
4️⃣ 点击 <strong>「开始解读」</strong><br/>
5️⃣ AI将输出：摘要、核心结论、月度执行计划<br/><br/>
💡 解读结果可收藏和导出，方便团队共享`,

  knowledge: `<strong>📒 知识库管理</strong><br/><br/>
知识库是脚本生成的基础数据来源，包含：<br/><br/>
🚗 <strong>品牌管理</strong> — 添加汽车品牌（如宝马、奔驰）<br/>
🚙 <strong>车型管理</strong> — 添加具体车型及价格区间<br/>
💡 <strong>卖点管理</strong> — 录入车型的核心卖点和亮点<br/>
🎁 <strong>促销管理</strong> — 维护当前优惠活动信息<br/><br/>
💡 <em>建议先完善知识库数据，这样生成的脚本内容会更准确丰富！</em>`,

  setting: `<strong>⚙️ AI配置设置</strong><br/><br/>
在使用AI功能前，需要配置接口参数：<br/><br/>
1️⃣ 进入 <strong>「系统设置」</strong> 页面<br/>
2️⃣ 在 <strong>「AI接口配置」</strong> 区域填写：<br/>
   • <strong>接口地址 (Base URL)</strong> — AI服务商API地址<br/>
   • <strong>API Key</strong> — 您的密钥（必填）<br/>
   • <strong>默认模型</strong> — 如 gpt-4、gpt-3.5-turbo 等<br/>
3️⃣ 点击 <strong>「测试连接」</strong> 验证配置<br/>
4️⃣ 测试通过后点击 <strong>「保存配置」</strong><br/><br/>
🔧 支持多供应商配置（OpenAI、Azure、国内大模型等）`,

  account: `<strong>👤 账号与权限</strong><br/><br/>
本系统支持两种用户角色：<br/><br/>
👑 <strong>管理员</strong> — 拥有所有功能权限<br/>
   • 体验账号管理（创建/删除/续期）<br/>
   • 系统设置与AI配置<br/>
   • 知识库完整管理<br/><br/>
👤 <strong>普通用户</strong> — 可使用核心功能<br/>
   • 脚本生成与管理<br/>
   • 政策解读<br/>
   • 个人账号设置（头像/昵称/密码）<br/><br/>
📝 进入 <strong>「账号管理」</strong> 可修改个人信息`
}

function toggleOpen() {
  isOpen.value = !isOpen.value
  if (isOpen.value) {
    hasOpened.value = true
    nextTick(() => scrollToBottom())
  }
}

function sendQuick(item: { key: string; label: string }) {
  messages.value.push({ role: 'user', content: item.label })
  showQuickActions.value = false
  typing.value = true
  setTimeout(() => {
    const reply = qaMap[item.key] || '抱歉，我暂时无法回答这个问题。'
    messages.value.push({ role: 'bot', content: reply })
    typing.value = false
    nextTick(() => scrollToBottom())
  }, 600)
}

function sendMessage() {
  const text = inputText.value.trim()
  if (!text) return
  messages.value.push({ role: 'user', content: text })
  inputText.value = ''
  showQuickActions.value = false
  typing.value = true

  setTimeout(() => {
    let reply = ''
    const lower = text.toLowerCase()
    if (lower.includes('生成') || lower.includes('脚本')) reply = qaMap.script
    else if (lower.includes('政策') || lower.includes('解读')) reply = qaMap.policy
    else if (lower.includes('知识') || lower.includes('品牌') || lower.includes('车型')) reply = qaMap.knowledge
    else if (lower.includes('设置') || lower.includes('api') || lower.includes('key') || lower.includes('配置')) reply = qaMap.setting
    else if (lower.includes('账号') || lower.includes('密码') || lower.includes('登录')) reply = qaMap.account
    else if (lower.includes('介绍') || lower.includes('什么') || lower.includes('功能')) reply = qaMap.intro
    else reply = `感谢您的提问！关于「${text}」，建议您：<br/><br/>1️⃣ 查看上方<strong>快捷问题</strong>获取帮助<br/>2️⃣ 或联系技术支持获取更多协助<br/><br/>💡 您也可以尝试输入关键词：脚本、政策、知识库、设置、账号`

    messages.value.push({ role: 'bot', content: reply })
    typing.value = false
    nextTick(() => scrollToBottom())
  }, 800)
}

function scrollToBottom() {
  if (msgContainer.value) {
    msgContainer.value.scrollTop = msgContainer.value.scrollHeight
  }
}

watch(() => messages.value.length, () => {
  nextTick(() => scrollToBottom())
})
</script>

<style scoped>
.smart-assistant { position: fixed; z-index: 9999; }

.float-btn {
  position: fixed;
  right: 0;
  bottom: 80px;
  width: 52px;
  padding: 8px 6px;
  background: transparent;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all .3s cubic-bezier(.34,1.56,.64,1);
  z-index: 10000;
}
.float-btn:hover {
  transform: translateX(-6px);
}

/* ===== 可爱动态小人 - 浅蓝色系 + 多动作 ===== */
.cute-bot {
  position: relative;
  width: 38px;
  height: 42px;
  animation: bot-act 16s ease-in-out infinite;
}

/* ===== 主动作序列 (16秒循环) =====
   0-20%   待机 (轻微晃动)
   22-31%  跳跃 (双跳)
   33-44%  趴下 (前倾低头)
   45-47%  过渡恢复
   48-58%  伸展 (举手伸懒腰)
   60-100% 待机恢复
*/
@keyframes bot-act {
  /* 待机 */
  0%, 19% { transform: translateY(0) rotate(0deg); }
  21% { transform: translateY(-1px) rotate(1deg); }

  /* 跳跃 */
  22% { transform: translateY(0) rotate(0deg); }
  24% { transform: translateY(-12px) rotate(0deg); }
  26% { transform: translateY(-12px) rotate(-3deg); }
  28% { transform: translateY(0) rotate(0deg); }
  29.5% { transform: translateY(-6px) rotate(0deg); }
  31% { transform: translateY(0) rotate(0deg); }

  /* 趴下 */
  33% { transform: translateY(0) rotate(0deg); }
  36% { transform: translateY(4px) rotate(15deg) scale(0.92, 0.88); }
  39% { transform: translateY(6px) rotate(18deg) scale(0.9, 0.85); }
  42% { transform: translateY(3px) rotate(10deg) scale(0.94, 0.9); }
  44% { transform: translateY(1px) rotate(5deg) scale(0.97, 0.95); }

  /* 伸展 */
  48% { transform: translateY(0) rotate(0deg) scale(1, 1); }
  51% { transform: translateY(-8px) rotate(0deg) scale(1.06, 0.96); }
  54% { transform: translateY(-10px) rotate(0deg) scale(1.08, 0.94); }
  58% { transform: translateY(-4px) rotate(0deg) scale(1.02, 0.98); }

  /* 恢复待机 */
  60%, 100% { transform: translateY(0) rotate(0deg) scale(1, 1); }
}

.bot-head {
  position: relative;
  width: 32px;
  height: 28px;
  background: linear-gradient(160deg, #d6ecff 0%, #a8d4ff 50%, #90c8ff 100%);
  border-radius: 15px 15px 13px 13px;
  margin: 0 auto;
  box-shadow:
    inset 0 -3px 6px rgba(70,130,200,.12),
    inset 0 2px 4px rgba(255,255,255,.5),
    0 2px 5px rgba(100,150,200,.15);
  animation: head-act 16s ease-in-out infinite;
  z-index: 2;
}

@keyframes head-act {
  /* 待机 - 轻微晃 */
  0%, 19% { transform: translateY(0) rotate(0deg); }
  21% { transform: translateY(-1px) rotate(1.5deg); }
  /* 跳跃 */
  22% { transform: translateY(0); }
  25% { transform: translateY(-2px); }
  29% { transform: translateY(-1px); }
  31% { transform: translateY(0); }
  /* 趴下 - 低头 */
  33% { transform: translateY(0) rotate(0deg); }
  37% { transform: translateY(4px) rotate(20deg); }
  40% { transform: translateY(6px) rotate(25deg); }
  43% { transform: translateY(2px) rotate(8deg); }
  45% { transform: translateY(0) rotate(3deg); }

  /* 伸展 - 抬头 */
  48% { transform: translateY(0); }
  52% { transform: translateY(-3px) rotate(-3deg); }
  57% { transform: translateY(-1px); }

  /* 恢复 */
  60%, 100% { transform: translateY(0) rotate(0deg); }
}

.bot-face {
  position: relative;
  padding-top: 5px;
  display: flex;
  flex-direction: column;
  align-items: center;
}

.bot-eyes {
  display: flex;
  gap: 8px;
  margin-bottom: 1px;
}
.eye {
  width: 5.5px;
  height: 6.5px;
  background: linear-gradient(180deg, #2a5a96 0%, #1e4070 100%);
  border-radius: 50%;
  position: relative;
  animation: blink 3.5s ease-in-out infinite;
}
.eye::after {
  content: '';
  position: absolute;
  top: 1px;
  left: 1.2px;
  width: 2.2px;
  height: 2.2px;
  background: #fff;
  border-radius: 50%;
}
.left { animation-delay: 0s; }
.right { animation-delay: .15s; }

@keyframes blink {
  0%, 92%, 100% { transform: scaleY(1); }
  96% { transform: scaleY(0.1); }
}

.bot-mouth {
  width: 5px;
  height: 2.5px;
  border-bottom: 2.5px solid #ff8ab5;
  border-radius: 0 0 10px 10px;
  margin-top: 1px;
  animation: mouth-smile 3s ease-in-out infinite;
}
@keyframes mouth-smile {
  0%, 100% { width: 5px; }
  50% { width: 6.5px; }
}

.bot-blush {
  position: absolute;
  width: 5.5px;
  height: 3px;
  background: rgba(255,140,170,.4);
  border-radius: 50%;
  top: 16px;
  filter: blur(.5px);
  animation: blush-pulse 2.5s ease-in-out infinite;
}
.left-blush { left: 1.5px; }
.right-blush { right: 1.5px; }

@keyframes blush-pulse {
  0%, 100% { opacity: .35; transform: scale(1); }
  50% { opacity: .65; transform: scale(1.15); }
}

/* 天线 */
.bot-antenna {
  position: absolute;
  top: -8px;
  left: 50%;
  transform: translateX(-50%);
  width: 2px;
  height: 8px;
  background: linear-gradient(to top, #90c8ff, #b8dbff);
  border-radius: 2px;
}
.antenna-ball {
  position: absolute;
  top: -5px;
  left: 50%;
  transform: translateX(-50%);
  width: 7px;
  height: 7px;
  background: linear-gradient(135deg, #ffc554 0%, #ffb030 100%);
  border-radius: 50%;
  box-shadow: 0 0 6px rgba(255,176,48,.45);
  animation: antenna-act 16s ease-in-out infinite alternate;
}
@keyframes antenna-act {
  /* 待机 - 微光 */
  0%, 19% { box-shadow: 0 0 4px rgba(255,176,48,.35); transform: translateX(-50%) scale(1); }
  /* 跳跃 - 亮 */
  24% { box-shadow: 0 0 12px rgba(255,176,48,.7), 0 0 20px rgba(255,200,80,.3); transform: translateX(-50%) scale(1.2); }
  29% { box-shadow: 0 0 8px rgba(255,176,48,.5); transform: translateX(-50%) scale(1.1); }
  /* 趴下 - 暗 */
  38% { box-shadow: 0 0 3px rgba(255,176,48,.25); transform: translateX(-50%) scale(.9); }
  45% { box-shadow: 0 0 5px rgba(255,176,48,.35); transform: translateX(-50%) scale(.96); }
  /* 伸展 - 最亮 */
  52% { box-shadow: 0 0 16px rgba(255,176,48,.9), 0 0 28px rgba(255,210,100,.5), 0 0 40px rgba(255,180,60,.2); transform: translateX(-50%) scale(1.3); }

  /* 恢复 */
  60%, 100% { box-shadow: 0 0 4px rgba(255,176,48,.35); transform: translateX(-50%) scale(1); }
}

/* 身体 */
.bot-body {
  position: relative;
  width: 24px;
  height: 15px;
  background: linear-gradient(175deg, #c5e0ff 0%, #98c8ff 60%, #7eb8f5 100%);
  border-radius: 8px 8px 12px 12px;
  margin: -2px auto 0;
  z-index: 1;
  box-shadow:
    inset 0 2px 3px rgba(255,255,255,.4),
    0 2px 5px rgba(100,150,200,.12);
  animation: body-act 16s ease-in-out infinite;
}

@keyframes body-act {
  /* 待机 */
  0%, 19% { transform: scaleY(1); }
  /* 跳跃 - 拉伸 */
  24% { transform: scaleY(1.15) scaleX(0.92); }
  28% { transform: scaleY(0.9) scaleX(1.05); }
  30% { transform: scaleY(1.08) scaleX(0.95); }
  31% { transform: scaleY(1); }
  /* 趴下 - 压扁 */
  38% { transform: scaleY(0.75) scaleX(1.15); }
  42% { transform: scaleY(0.88) scaleX(1.05); }
  45% { transform: scaleY(0.96) scaleX(1.02); }
  /* 伸展 - 拉长 */
  52% { transform: scaleY(1.18) scaleX(0.88); }
  57% { transform: scaleY(1); }

  /* 恢复 */
  60%, 100% { transform: scaleY(1); }
}

.bot-arm {
  position: absolute;
  width: 4.5px;
  height: 13px;
  background: linear-gradient(to bottom, #a8d0ff, #88bbf5);
  border-radius: 2.5px;
  top: -1px;
}
.left-arm {
  left: -4px;
  transform-origin: top center;
  animation: arm-left-act 16s ease-in-out infinite;
}
.right-arm {
  right: -4px;
  transform-origin: top center;
  animation: arm-right-act 16s ease-in-out infinite;
}

@keyframes arm-left-act {
  /* 待机 */
  0%, 19% { transform: rotate(8deg); }
  21% { transform: rotate(4deg); }
  /* 跳跃 - 张开 */
  22% { transform: rotate(8deg); }
  25% { transform: rotate(-25deg); }
  28% { transform: rotate(8deg); }
  30% { transform: rotate(-15deg); }
  31% { transform: rotate(8deg); }
  /* 趴下 - 前伸 */
  33% { transform: rotate(8deg); }
  37% { transform: rotate(35deg); }
  40% { transform: rotate(45deg); }
  43% { transform: rotate(12deg); }
  45% { transform: rotate(6deg); }
  /* 伸展 - 大举 */
  48% { transform: rotate(8deg); }
  52% { transform: rotate(-55deg); }
  55% { transform: rotate(-65deg); }
  58% { transform: rotate(-10deg); }

  /* 恢复 */
  60%, 100% { transform: rotate(8deg); }
}

@keyframes arm-right-act {
  /* 待机 */
  0%, 19% { transform: rotate(-8deg); }
  21% { transform: rotate(-4deg); }
  /* 跳跃 - 张开 */
  22% { transform: rotate(-8deg); }
  25% { transform: rotate(25deg); }
  28% { transform: rotate(-8deg); }
  30% { transform: rotate(15deg); }
  31% { transform: rotate(-8deg); }
  /* 趴下 - 前伸 */
  33% { transform: rotate(-8deg); }
  37% { transform: rotate(-35deg); }
  40% { transform: rotate(-45deg); }
  43% { transform: rotate(-12deg); }
  45% { transform: rotate(-6deg); }
  /* 伸展 - 大举 */
  48% { transform: rotate(-8deg); }
  52% { transform: rotate(55deg); }
  55% { transform: rotate(65deg); }
  58% { transform: rotate(10deg); }

  /* 恢复 */
  60%, 100% { transform: rotate(-8deg); }
}

.btn-badge {
  position: absolute;
  top: 4px;
  right: 4px;
  width: 12px;
  height: 12px;
  border-radius: 50%;
  background: #F56C6C;
  animation: pulse-dot 2s infinite;
}

@keyframes pulse-dot {
  0%, 100% { opacity: 1; transform: scale(1); }
  50% { opacity: .6; transform: scale(1.3); }
}

.chat-panel {
  position: fixed;
  right: 0;
  bottom: 60px;
  width: 380px;
  height: 560px;
  border-radius: 16px 0 0 16px;
  background: #fff;
  box-shadow: -6px 4px 28px rgba(0, 0, 0, 0.12), -1px 2px 8px rgba(0, 0, 0, 0.06);
  display: flex;
  flex-direction: column;
  overflow: hidden;
  z-index: 10000;
}

.panel-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 14px 18px;
  background: linear-gradient(135deg, #409EFF 0%, #337ecc 100%);
  color: #fff;
}
.header-left { display: flex; align-items: center; gap: 10px; }
.bot-avatar { font-size: 26px; }
.header-left strong { font-size: 15px; display: block; }
.bot-status {
  font-size: 11px;
  opacity: .85;
  display: flex;
  align-items: center;
  gap: 4px;
}
.bot-status::before {
  content: '';
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: #67C23A;
  display: inline-block;
}
.close-btn {
  cursor: pointer;
  font-size: 18px;
  opacity: .85;
  transition: opacity .2s;
}
.close-btn:hover { opacity: 1; }

.panel-body {
  flex: 1;
  overflow-y: auto;
  padding: 14px 16px;
  display: flex;
  flex-direction: column;
  gap: 10px;
  background: #f8f9fc;
}
.msg-row { display: flex; align-items: flex-start; gap: 8px; max-width: 100%; }
.msg-row.user { flex-direction: row-reverse; }
.msg-avatar {
  width: 30px;
  height: 30px;
  border-radius: 50%;
  background: #e8ecf1;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 15px;
  flex-shrink: 0;
}
.msg-bubble {
  max-width: 280px;
  padding: 10px 14px;
  border-radius: 12px;
  font-size: 13px;
  line-height: 1.65;
  word-break: break-word;
}
.msg-row.bot .msg-bubble {
  background: #fff;
  border: 1px solid #e8ecf1;
  color: #333;
  border-top-left-radius: 4px;
}
.msg-row.user .msg-bubble {
  background: linear-gradient(135deg, #409EFF 0%, #337ecc 100%);
  color: #fff;
  border-top-right-radius: 4px;
}

.quick-actions {
  padding: 8px 16px 4px;
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  border-top: 1px solid #eee;
  background: #fafbfc;
}
.quick-btn {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  padding: 5px 11px;
  border-radius: 20px;
  background: #fff;
  border: 1px solid #dcdfe6;
  font-size: 12px;
  color: #555;
  cursor: pointer;
  transition: all .2s;
}
.quick-btn:hover {
  border-color: #409EFF;
  color: #409EFF;
  background: #ecf5ff;
}

.panel-footer {
  padding: 12px 14px;
  border-top: 1px solid #eee;
  background: #fff;
}
.panel-footer :deep(.el-input-group__append) {
  background: #409EFF;
  border-color: #409EFF;
  color: #fff;
  padding: 0 14px;
}
.panel-footer :deep(.el-input-group__append:hover) {
  background: #337ecc;
}

/* 动画 */
.panel-fade-enter-active { transition: all .28s ease-out; }
.panel-fade-leave-active { transition: all .2s ease-in; }
.panel-fade-enter-from {
  opacity: 0;
  transform: translateY(20px) scale(.95);
}
.panel-fade-leave-to {
  opacity: 0;
  transform: translateY(10px) scale(.98);
}

.float-bounce-enter-active { transition: transform .35s cubic-bezier(.34,1.56,.64,1); }
.float-bounce-leave-active { transition: transform .2s ease-in; }
.float-bounce-enter-from { transform: scale(0); }
.float-bounce-leave-to { transform: scale(0); }
</style>
