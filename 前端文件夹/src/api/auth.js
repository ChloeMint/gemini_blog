import api from './config.js'

// 认证相关API
export const authAPI = {
  // 用户注册
  register: (userData) => api.post('/register', userData),

  // 用户登录
  login: (credentials) => api.post('/login', credentials),

  // 获取当前用户信息
  getCurrentUser: () => api.get('/users/me'),

  // 更新用户信息
  updateUser: (userData) => api.put('/users/me', userData),

  // 上传头像
  uploadAvatar: (formData) => api.post('/users/me/avatar', formData, {
    headers: {
      'Content-Type': 'multipart/form-data'
    }
  })
}