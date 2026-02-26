import api from './config.js'

// 标签相关API
export const tagAPI = {
  // 获取所有标签（需要认证）
  getTags: () => api.get('/tags'),

  // 获取公开标签列表（不需要认证）
  getPublicTags: () => api.get('/public/tags')
}

// 管理员相关API
export const adminAPI = {
  // 获取所有用户（管理员）
  getUsers: (params = {}) => api.get('/admin/users', { params }),

  // 更新用户状态（管理员）
  updateUserStatus: (userId, statusData) => api.put(`/admin/users/${userId}/status`, statusData)
}