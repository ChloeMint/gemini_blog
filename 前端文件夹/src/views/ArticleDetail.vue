<template>
  <div class="article-detail" v-loading="loading">
    <div v-if="article" class="article-container">
      <!-- 文章头部 -->
      <div class="article-header">
        <h1>{{ article.articleName }}</h1>
        <div class="article-meta">
          <span class="author">
            <el-icon><User /></el-icon>
            {{ article.author }}
          </span>
          <span class="date">
            <el-icon><Clock /></el-icon>
            {{ formatDate(article.created_at) }}
          </span>
          <span class="views">
            <el-icon><View /></el-icon>
            {{ article.view_count }} 阅读
          </span>
          <span v-if="article.tag" class="tag">
            <el-tag>{{ article.tag }}</el-tag>
          </span>
        </div>

        <!-- 文章操作 -->
        <div v-if="canEditArticle" class="article-actions">
          <el-button @click="editArticle">
            <el-icon><Edit /></el-icon>
            编辑
          </el-button>
          <el-button type="danger" @click="deleteArticle">
            <el-icon><Delete /></el-icon>
            删除
          </el-button>
        </div>
      </div>

      <!-- 文章内容 -->
      <div class="article-content">
        <div class="content" v-html="formatContent(article.content)"></div>
      </div>

      <!-- 文章底部信息 -->
      <div class="article-footer">
        <div class="publish-info">
          <p v-if="article.published_at">
            发布于 {{ formatDate(article.published_at) }}
          </p>
          <p>最后更新于 {{ formatDate(article.updated_at) }}</p>
        </div>
      </div>
    </div>

    <!-- 404状态 -->
    <div v-else-if="!loading" class="not-found">
      <el-empty description="文章不存在或已被删除">
        <el-button @click="$router.push('/articles')">返回文章列表</el-button>
      </el-empty>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { useAuth } from '@/composables/useAuth.js'
import { articleAPI } from '@/api/article.js'
import { User, Clock, View, Edit, Delete } from '@element-plus/icons-vue'

const router = useRouter()
const route = useRoute()
const { user, isAuthenticated, isAdmin } = useAuth()

const loading = ref(false)
const article = ref(null)
const articleId = parseInt(route.params.id)

// 计算属性：判断是否可以编辑文章
const canEditArticle = computed(() => {
  return isAuthenticated.value && article.value && (
    isAdmin.value ||
    user.value?.user_id === article.value.user_id
  )
})

// 获取文章详情
const fetchArticle = async () => {
  loading.value = true
  try {
    let response
    if (isAuthenticated.value) {
      // 已登录用户使用认证API
      response = await articleAPI.getArticle(articleId)
    } else {
      // 未登录用户使用公开API
      response = await articleAPI.getPublicArticle(articleId)
    }
    article.value = response
  } catch (error) {
    console.error('获取文章详情失败:', error)
    if (error.response?.status === 404 || error.message.includes('文章不存在')) {
      article.value = null
    } else {
      ElMessage.error('获取文章详情失败')
    }
  } finally {
    loading.value = false
  }
}

// 编辑文章
const editArticle = () => {
  router.push(`/articles/${articleId}/edit`)
}

// 删除文章
const deleteArticle = async () => {
  try {
    await ElMessageBox.confirm(
      `确定要删除文章"${article.value.articleName}"吗？此操作不可恢复。`,
      '确认删除',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )

    await articleAPI.deleteArticle(articleId)
    ElMessage.success('文章删除成功')
    router.push('/articles')
  } catch (error) {
    if (error !== 'cancel') {
      console.error('删除文章失败:', error)
      ElMessage.error('删除文章失败')
    }
  }
}

// 格式化内容（简单处理换行）
const formatContent = (content) => {
  if (!content) return ''
  return content.replace(/\n/g, '<br>')
}

// 格式化日期
const formatDate = (dateString) => {
  if (!dateString) return ''
  const date = new Date(dateString)
  return date.toLocaleString('zh-CN')
}

// 初始化
onMounted(() => {
  fetchArticle()
})
</script>

<style scoped>
.article-detail {
  max-width: 800px;
  margin: 0 auto;
}

.article-container {
  background: white;
  border-radius: 8px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);
  overflow: hidden;
}

.article-header {
  padding: 30px;
  border-bottom: 1px solid #ebeef5;
}

.article-header h1 {
  font-size: 2rem;
  color: #303133;
  margin: 0 0 20px 0;
  line-height: 1.4;
}

.article-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 20px;
  color: #606266;
  font-size: 0.9rem;
  margin-bottom: 20px;
}

.article-meta span {
  display: flex;
  align-items: center;
  gap: 6px;
}

.article-actions {
  display: flex;
  gap: 10px;
}

.article-content {
  padding: 30px;
  line-height: 1.8;
}

.content {
  color: #303133;
  font-size: 1.1rem;
}

.article-footer {
  padding: 20px 30px;
  border-top: 1px solid #ebeef5;
  background: #fafafa;
}

.publish-info p {
  margin: 5px 0;
  color: #909399;
  font-size: 0.9rem;
}

.not-found {
  text-align: center;
  margin: 60px 0;
}

@media (max-width: 768px) {
  .article-header {
    padding: 20px;
  }

  .article-content {
    padding: 20px;
  }

  .article-footer {
    padding: 15px 20px;
  }

  .article-meta {
    gap: 15px;
  }

  .article-actions {
    justify-content: center;
  }
}
</style>