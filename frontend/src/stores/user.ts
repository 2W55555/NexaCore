import { defineStore } from 'pinia'
import { ref } from 'vue'
import api from '@/api'

export const useUserStore = defineStore('user', () => {
  const token = ref(localStorage.getItem('token') || '')
  const userInfo = ref<any>(null)

  const isLoggedIn = ref(!!token.value)

  async function login(username: string, password: string) {
    const params = new URLSearchParams()
    params.append('username', username)
    params.append('password', password)
    const res = await api.post('/auth/login', params)
    token.value = res.data.access_token
    userInfo.value = res.data.user
    localStorage.setItem('token', res.data.access_token)
    isLoggedIn.value = true
    return res.data
  }

  async function register(username: string, password: string) {
    const res = await api.post('/auth/register', { username, password })
    return res.data
  }

  async function fetchProfile() {
    try {
      const res = await api.get('/auth/profile')
      userInfo.value = res.data
      return res.data
    } catch (e) {
      logout()
      throw e
    }
  }

  function logout() {
    token.value = ''
    userInfo.value = null
    localStorage.removeItem('token')
    isLoggedIn.value = false
  }

  return {
    token,
    userInfo,
    isLoggedIn,
    login,
    register,
    fetchProfile,
    logout
  }
})
