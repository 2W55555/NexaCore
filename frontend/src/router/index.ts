import { createRouter, createWebHistory } from 'vue-router'
import { useUserStore } from '@/stores/user'

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/Login.vue'),
    meta: { requiresAuth: false }
  },
  {
    path: '/',
    component: () => import('@/layouts/MainLayout.vue'),
    meta: { requiresAuth: true },
    children: [
      {
        path: '',
        name: 'Dashboard',
        component: () => import('@/views/Dashboard.vue'),
        meta: { title: '工作台' }
      },
      {
        path: 'generate',
        name: 'Generate',
        component: () => import('@/views/Generate.vue'),
        meta: { title: '脚本生成器' }
      },
      {
        path: 'scripts',
        name: 'ScriptList',
        component: () => import('@/views/ScriptList.vue'),
        meta: { title: '脚本库' }
      },
      {
        path: 'scripts/:id',
        name: 'ScriptDetail',
        component: () => import('@/views/ScriptDetail.vue'),
        meta: { title: '脚本详情' }
      },
      {
        path: 'knowledge',
        name: 'KnowledgeBase',
        component: () => import('@/views/KnowledgeBase.vue'),
        meta: { title: '知识库管理' }
      },
      {
        path: 'templates',
        name: 'Templates',
        component: () => import('@/views/Templates.vue'),
        meta: { title: '提示词工作台' }
      },
      {
        path: 'settings',
        name: 'Settings',
        component: () => import('@/views/Settings.vue'),
        meta: { title: '系统设置', requiresAdmin: true }
      },
      {
        path: 'account',
        name: 'Account',
        component: () => import('@/views/Account.vue'),
        meta: { title: '账号管理' }
      },
      {
        path: 'policy',
        name: 'PolicyInterpret',
        component: () => import('@/views/PolicyInterpret.vue'),
        meta: { title: '政策解读' }
      },
      {
        path: 'announcements',
        name: 'Announcements',
        component: () => import('@/views/Announcement.vue'),
        meta: { title: '公告中心' }
      },
      {
        path: 'trial-users',
        name: 'TrialUsers',
        component: () => import('@/views/TrialUsers.vue'),
        meta: { title: '体验账号管理', requiresAdmin: true }
      },
      {
        path: 'livestream',
        name: 'LiveStream',
        component: () => import('@/views/LiveStream.vue'),
        meta: { title: '直播管理' }
      }
    ]
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach((to, _from, next) => {
  const userStore = useUserStore()
  if (to.meta.requiresAuth !== false && !userStore.isLoggedIn) {
    next('/login')
  } else if (to.path === '/login' && userStore.isLoggedIn) {
    next('/')
  } else if (to.meta.requiresAdmin && userStore.userInfo && userStore.userInfo.role !== 'admin') {
    next('/')
  } else {
    next()
  }
})

export default router
