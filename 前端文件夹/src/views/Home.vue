<template>
  <div class="home">
    <!-- 欢迎区域 -->
    <el-card class="welcome-card" shadow="never">
      <div class="welcome-content">
        <h1>欢迎来到个人博客</h1>
        <p class="welcome-desc">分享技术见解，记录生活点滴，发现更多精彩内容</p>
        <div class="welcome-actions">
          <el-button type="primary" size="large" @click="$router.push('/articles')">
            浏览文章
          </el-button>
          <el-button v-if="!isAuthenticated" size="large" @click="$router.push('/register')">
            开始写作
          </el-button>
        </div>
      </div>
    </el-card>

    <!-- 最新文章 -->
    <div class="section">
      <h2>最新文章</h2>
      <div v-loading="loading" class="articles-grid">
        <el-card
          v-for="article in recentArticles"
          :key="article.article_id"
          class="article-card"
          shadow="hover"
          @click="goToArticle(article.article_id)"
        >
          <div class="article-content">
            <h3>{{ article.articleName }}</h3>
            <p class="article-summary">{{ truncateText(article.content, 100) }}</p>
            <div class="article-meta">
              <span class="author">{{ article.author }}</span>
              <span class="date">{{ formatDate(article.created_at) }}</span>
              <span class="views">阅读 {{ article.view_count }}</span>
            </div>
            <div class="article-tags">
              <el-tag v-if="article.tag" size="small">{{ article.tag }}</el-tag>
            </div>
          </div>
        </el-card>
      </div>

      <div class="load-more">
        <el-button type="primary" @click="$router.push('/articles')">
          查看更多文章
        </el-button>
      </div>
    </div>

    <!-- 热门标签 -->
    <div class="section">
      <h2>热门标签</h2>
      <div v-loading="tagsLoading" class="tags-cloud">
        <el-tag
          v-for="tag in tags"
          :key="tag.tag_id"
          size="large"
          @click="searchByTag(tag.tag_name)"
          class="tag-item"
        >
          {{ tag.tag_name }} ({{ tag.article_count }})
        </el-tag>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuth } from '@/composables/useAuth.js'
import { articleAPI } from '@/api/article.js'
import { tagAPI } from '@/api/tag.js'

const router = useRouter()
const { isAuthenticated } = useAuth()

const loading = ref(false)
const tagsLoading = ref(false)
const recentArticles = ref([])
const tags = ref([])

// 获取最新文章
const fetchRecentArticles = async () => {
  loading.value = true
  try {
    const response = await articleAPI.getPublicArticles({
      limit: 6,
      skip: 0
    })
    recentArticles.value = response || []
  } catch (error) {
    console.error('获取文章失败:', error)
  } finally {
    loading.value = false
  }
}

// 获取标签
const fetchTags = async () => {
  tagsLoading.value = true
  try {
    const response = await tagAPI.getPublicTags()
    tags.value = response || []
  } catch (error) {
    console.error('获取标签失败:', error)
  } finally {
    tagsLoading.value = false
  }
}

// 跳转到文章详情
const goToArticle = (articleId) => {
  router.push(`/articles/${articleId}`)
}

// 按标签搜索
const searchByTag = (tagName) => {
  router.push(`/articles?tag=${encodeURIComponent(tagName)}`)
}

// 截断文本
const truncateText = (text, maxLength) => {
  if (!text) return ''
  return text.length > maxLength ? text.substring(0, maxLength) + '...' : text
}

// 格式化日期
const formatDate = (dateString) => {
  if (!dateString) return ''
  const date = new Date(dateString)
  return date.toLocaleDateString('zh-CN')
}

// 初始化
onMounted(() => {
  fetchRecentArticles()
  fetchTags()
})
</script>

<style scoped>
.home {
  max-width: 1200px;
  margin: 0 auto;
}

.welcome-card {
  margin-bottom: 40px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border: none;
}

.welcome-content {
  text-align: center;
  padding: 60px 20px;
}

.welcome-content h1 {
  font-size: 3rem;
  margin-bottom: 20px;
  font-weight: 300;
}

.welcome-desc {
  font-size: 1.2rem;
  margin-bottom: 40px;
  opacity: 0.9;
}

.welcome-actions {
  display: flex;
  gap: 20px;
  justify-content: center;
}

.section {
  margin-bottom: 40px;
}

.section h2 {
  font-size: 2rem;
  margin-bottom: 30px;
  color: #303133;
  border-bottom: 3px solid #409eff;
  padding-bottom: 10px;
  display: inline-block;
}

.articles-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(350px, 1fr));
  gap: 20px;
  margin-bottom: 30px;
}

.article-card {
  cursor: pointer;
  transition: transform 0.3s, box-shadow 0.3s;
  height: fit-content;
}

.article-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 8px 25px rgba(0, 0, 0, 0.15);
}

.article-content h3 {
  font-size: 1.2rem;
  margin-bottom: 10px;
  color: #303133;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.article-summary {
  color: #606266;
  margin-bottom: 15px;
  line-height: 1.6;
  display: -webkit-box;
  -webkit-line-clamp: 3;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.article-meta {
  display: flex;
  gap: 15px;
  font-size: 0.9rem;
  color: #909399;
  margin-bottom: 10px;
}

.article-tags {
  margin-top: 10px;
}

.load-more {
  text-align: center;
  margin-top: 30px;
}

.tags-cloud {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
}

.tag-item {
  cursor: pointer;
  transition: all 0.3s;
}

.tag-item:hover {
  transform: scale(1.05);
}

@media (max-width: 768px) {
  .welcome-content h1 {
    font-size: 2rem;
  }

  .welcome-actions {
    flex-direction: column;
    align-items: center;
  }

  .articles-grid {
    grid-template-columns: 1fr;
  }
}
</style>