import api from './config.js'

// 文章相关API
export const articleAPI = {
  // 获取文章列表（需要认证）
  getArticles: (params = {}) => api.get('/articles', { params }),

  // 获取公开文章列表（不需要认证）
  getPublicArticles: (params = {}) => api.get('/public/articles', { params }),

  // 获取单篇文章（需要认证）
  getArticle: (id) => api.get(`/articles/${id}`),

  // 获取公开单篇文章（不需要认证）
  getPublicArticle: (id) => api.get(`/public/articles/${id}`),

  // 创建文章
  createArticle: (articleData) => api.post('/articles', articleData),

  // 更新文章
  updateArticle: (id, articleData) => api.put(`/articles/${id}`, articleData),

  // 删除文章
  deleteArticle: (id) => api.delete(`/articles/${id}`),

  // 搜索文章
  searchArticles: (params) => api.get('/articles/search', { params })
}