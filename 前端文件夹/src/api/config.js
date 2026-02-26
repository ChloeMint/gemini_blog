import axios from 'axios'

// 创建axios实例
const api = axios.create({
  baseURL: '/api', // 通过vite代理到后端
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json'
  }
})

// 请求拦截器 - 添加认证token
api.interceptors.request.use(
  config => {
    const token = localStorage.getItem('token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  error => {
    return Promise.reject(error)
  }
)

// 响应拦截器 - 处理错误
api.interceptors.response.use(
  response => {
    return response.data
  },
  error => {
    if (error.response) {
      const { status, data } = error.response

      // 处理认证错误
      if (status === 401) {
        localStorage.removeItem('token')
        localStorage.removeItem('user')
        window.location.href = '/login'
        return Promise.reject(new Error('请重新登录'))
      }

      // 处理权限错误
      if (status === 403) {
        return Promise.reject(new Error('权限不足'))
      }

      // 处理其他错误
      const message = data.detail || data.message || '请求失败'
      return Promise.reject(new Error(message))
    }

    return Promise.reject(new Error('网络错误，请稍后重试'))
  }
)

export default api