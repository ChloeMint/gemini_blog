<template>
  <div class="article-list">
    <!-- 页面标题和操作 -->
    <div class="page-header">
      <h1>文章列表</h1>
      <div class="header-actions">
        <el-input
          v-model="searchQuery"
          placeholder="搜索文章..."
          style="width: 300px"
          clearable
          @input="handleSearch"
        >
          <template #prefix>
            <el-icon><Search /></el-icon>
          </template>
        </el-input>

        <el-select
          v-model="selectedTag"
          placeholder="选择标签"
          style="width: 150px"
          clearable
          @change="handleTagFilter"
        >
          <el-option
            v-for="tag in tags"
            :key="tag.tag_id"
            :label="tag.tag_name"
            :value="tag.tag_name"
          />
        </el-select>

        <el-button
          v-if="isAuthenticated && user?.role !== 'reader'"
          type="primary"
          @click="$router.push('/articles/create')"
        >
          <el-icon><Plus /></el-icon>
          写文章
        </el-button>
      </div>
    </div>

    <!-- 文章列表 -->
    <div v-loading="loading" class="articles-container">
      <el-row :gutter="20">
        <el-col
          v-for="article in articles"
          :key="article.article_id"
          :xs="24"
          :sm="12"
          :md="8"
          :lg="6"
        >
          <el-card
            class="article-card"
            shadow="hover"
            @click="goToArticle(article.article_id)"
          >
            <div class="article-content">
              <h3>{{ article.articleName }}</h3>
              <p class="article-summary">{{ truncateText(article.content, 80) }}</p>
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
                  {{ article.view_count }}
                </span>
              </div>
              <div class="article-tags">
                <el-tag v-if="article.tag" size="small">{{ article.tag }}</el-tag>
              </div>
            </div>

            <!-- 文章操作菜单（如果是作者或管理员） -->
            <div
              v-if="canEditArticle(article)"
              class="article-actions"
              @click.stop
            >
              <el-button
                type="text"
                size="small"
                @click="editArticle(article.article_id)"
              >
                编辑
              </el-button>
              <el-button
                type="text"
                size="small"
                style="color: #f56c6c"
                @click="deleteArticle(article)"
              >
                删除
              </el-button>
            </div>
          </el-card>
        </el-col>
      </el-row>

      <!-- 空状态 -->
      <div v-if="!loading && articles.length === 0" class="empty-state">
        <el-empty description="暂无文章">
          <el-button
            v-if="isAuthenticated && user?.role !== 'reader'"
            type="primary"
            @click="$router.push('/articles/create')"
          >
            写第一篇文章
          </el-button>
        </el-empty>
      </div>
    </div>

    <!-- 分页 -->
    <div v-if="total > 0" class="pagination">
      <el-pagination
        v-model:current-page="currentPage"
        v-model:page-size="pageSize"
        :page-sizes="[12, 24, 36]"
        :total="total"
        layout="total, sizes, prev, pager, next, jumper"
        @size-change="handleSizeChange"
        @current-change="handleCurrentChange"
      />
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { useAuth } from '@/composables/useAuth.js'
import { articleAPI } from '@/api/article.js'
import { tagAPI } from '@/api/tag.js'
import {
  Search,
  Plus,
  User,
  Clock,
  View
} from '@element-plus/icons-vue'

const router = useRouter()
const route = useRoute()
const { user, isAuthenticated, isAdmin } = useAuth()

const loading = ref(false)
const articles = ref([])
const tags = ref([])
const total = ref(0)
const currentPage = ref(1)
const pageSize = ref(12)
const searchQuery = ref('')
const selectedTag = ref('')

// 计算属性：判断是否可以编辑文章
const canEditArticle = (article) => {
  return isAuthenticated.value && (
    isAdmin.value ||
    user.value?.user_id === article.user_id
  )
}

// 获取文章列表
const fetchArticles = async () => {
  loading.value = true
  try {
    const params = {
      limit: pageSize.value,
      skip: (currentPage.value - 1) * pageSize.value
    }

    if (searchQuery.value) {
      params.q = searchQuery.value
    }

    if (selectedTag.value) {
      params.tag = selectedTag.value
    }

    let response
    if (isAuthenticated.value) {
      // 已登录用户使用认证API，可以看到所有文章
      response = await articleAPI.getArticles(params)
      articles.value = response || []
    } else {
      // 未登录用户使用公开API，只看到已发布文章
      response = await articleAPI.getPublicArticles(params)
      articles.value = response || []
    }

    total.value = articles.value.length // 简化处理，实际应该从API返回total
  } catch (error) {
    console.error('获取文章列表失败:', error)
    ElMessage.error('获取文章列表失败')
  } finally {
    loading.value = false
  }
}

// 获取标签列表
const fetchTags = async () => {
  try {
    const response = await tagAPI.getPublicTags()
    tags.value = response || []
  } catch (error) {
    console.error('获取标签失败:', error)
  }
}

// 处理搜索
const handleSearch = () => {
  currentPage.value = 1
  fetchArticles()
}

// 处理标签筛选
const handleTagFilter = () => {
  currentPage.value = 1
  fetchArticles()
}

// 处理页面大小变化
const handleSizeChange = (newSize) => {
  pageSize.value = newSize
  currentPage.value = 1
  fetchArticles()
}

// 处理页码变化
const handleCurrentChange = (newPage) => {
  currentPage.value = newPage
  fetchArticles()
}

// 跳转到文章详情
const goToArticle = (articleId) => {
  router.push(`/articles/${articleId}`)
}

// 编辑文章
const editArticle = (articleId) => {
  router.push(`/articles/${articleId}/edit`)
}

// 删除文章
const deleteArticle = async (article) => {
  try {
    await ElMessageBox.confirm(
      `确定要删除文章"${article.articleName}"吗？此操作不可恢复。`,
      '确认删除',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )

    await articleAPI.deleteArticle(article.article_id)
    ElMessage.success('文章删除成功')
    fetchArticles()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('删除文章失败:', error)
      ElMessage.error('删除文章失败')
    }
  }
}

// 工具函数
const truncateText = (text, maxLength) => {
  if (!text) return ''
  return text.length > maxLength ? text.substring(0, maxLength) + '...' : text
}

const formatDate = (dateString) => {
  if (!dateString) return ''
  const date = new Date(dateString)
  return date.toLocaleDateString('zh-CN')
}

// 初始化
onMounted(() => {
  // 从URL参数初始化搜索条件
  const query = route.query
  if (query.q) searchQuery.value = query.q
  if (query.tag) selectedTag.value = query.tag
  if (query.page) currentPage.value = parseInt(query.page)

  fetchArticles()
  fetchTags()
})
</script>

<style scoped>
.article-list {
  max-width: 1200px;
  margin: 0 auto;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 30px;
  flex-wrap: wrap;
  gap: 20px;
}

.page-header h1 {
  margin: 0;
  color: #303133;
}

.header-actions {
  display: flex;
  gap: 15px;
  align-items: center;
  flex-wrap: wrap;
}

.articles-container {
  margin-bottom: 40px;
}

.article-card {
  height: 100%;
  cursor: pointer;
  transition: transform 0.3s, box-shadow 0.3s;
  position: relative;
}

.article-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 8px 25px rgba(0, 0, 0, 0.15);
}

.article-content {
  height: 100%;
  display: flex;
  flex-direction: column;
}

.article-content h3 {
  font-size: 1.1rem;
  margin-bottom: 10px;
  color: #303133;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
  line-height: 1.4;
}

.article-summary {
  color: #606266;
  margin-bottom: 15px;
  line-height: 1.5;
  flex: 1;
  display: -webkit-box;
  -webkit-line-clamp: 3;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.article-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  font-size: 0.85rem;
  color: #909399;
  margin-bottom: 10px;
}

.article-meta span {
  display: flex;
  align-items: center;
  gap: 4px;
}

.article-tags {
  margin-top: auto;
}

.article-actions {
  position: absolute;
  top: 10px;
  right: 10px;
  background: rgba(255, 255, 255, 0.9);
  border-radius: 4px;
  padding: 5px;
  opacity: 0;
  transition: opacity 0.3s;
}

.article-card:hover .article-actions {
  opacity: 1;
}

.empty-state {
  text-align: center;
  margin: 60px 0;
}

.pagination {
  display: flex;
  justify-content: center;
  margin-top: 40px;
}

@media (max-width: 768px) {
  .page-header {
    flex-direction: column;
    align-items: stretch;
  }

  .header-actions {
    justify-content: center;
  }

  .article-meta {
    justify-content: center;
  }
}
</style>