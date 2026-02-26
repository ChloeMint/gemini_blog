import { ref, computed } from 'vue'
import { authAPI } from '@/api/auth.js'

const user = ref(JSON.parse(localStorage.getItem('user') || 'null'))
const token = ref(localStorage.getItem('token') || '')

export const useAuth = () => {
  // 计算属性
  const isAuthenticated = computed(() => !!token.value)
  const isAdmin = computed(() => user.value?.role === 'admin')
  const userInfo = computed(() => user.value)

  // 登录
  const login = async (credentials) => {
    try {
      const response = await authAPI.login(credentials)
      const { access_token } = response

      // 保存token
      token.value = access_token
      localStorage.setItem('token', access_token)

      // 获取用户信息
      await fetchUserInfo()

      return { success: true }
    } catch (error) {
      return { success: false, error: error.message }
    }
  }

  // 注册
  const register = async (userData) => {
    try {
      const response = await authAPI.register(userData)
      return { success: true, data: response }
    } catch (error) {
      return { success: false, error: error.message }
    }
  }

  // 获取用户信息
  const fetchUserInfo = async () => {
    try {
      const userData = await authAPI.getCurrentUser()
      user.value = userData
      localStorage.setItem('user', JSON.stringify(userData))
      return { success: true, data: userData }
    } catch (error) {
      logout()
      return { success: false, error: error.message }
    }
  }

  // 更新用户信息
  const updateUser = async (userData) => {
    try {
      const updatedUser = await authAPI.updateUser(userData)
      user.value = updatedUser
      localStorage.setItem('user', JSON.stringify(updatedUser))
      return { success: true, data: updatedUser }
    } catch (error) {
      return { success: false, error: error.message }
    }
  }

  // 上传头像
  const uploadAvatar = async (file) => {
    try {
      const formData = new FormData()
      formData.append('file', file)

      const response = await authAPI.uploadAvatar(formData)
      // 更新用户头像信息
      if (user.value) {
        user.value.avatar = response.avatar_url
        localStorage.setItem('user', JSON.stringify(user.value))
      }
      return { success: true, data: response }
    } catch (error) {
      return { success: false, error: error.message }
    }
  }

  // 登出
  const logout = () => {
    user.value = null
    token.value = ''
    localStorage.removeItem('user')
    localStorage.removeItem('token')
  }

  // 初始化 - 检查token有效性
  const initAuth = async () => {
    if (token.value && !user.value) {
      await fetchUserInfo()
    }
  }

  return {
    // 状态
    user: userInfo,
    isAuthenticated,
    isAdmin,

    // 方法
    login,
    register,
    logout,
    updateUser,
    uploadAvatar,
    fetchUserInfo,
    initAuth
  }
}