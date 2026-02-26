<template>
  <div class="profile">
    <div class="profile-container">
      <el-card class="profile-card" shadow="never">
        <template #header>
          <h2>个人中心</h2>
        </template>

        <el-tabs v-model="activeTab">
          <!-- 基本信息 -->
          <el-tab-pane label="基本信息" name="basic">
            <div class="profile-basic">
              <div class="avatar-section">
                <div class="avatar-display">
                  <el-avatar
                    :size="120"
                    :src="user?.avatar ? `/api/uploads/avatars/${user.avatar}` : undefined"
                  >
                    {{ user?.userName?.charAt(0)?.toUpperCase() }}
                  </el-avatar>
                  <div class="avatar-actions">
                    <el-upload
                      ref="uploadRef"
                      action=""
                      :auto-upload="false"
                      :on-change="handleAvatarChange"
                      :show-file-list="false"
                      accept="image/*"
                    >
                      <el-button size="small" type="primary">
                        <el-icon><Upload /></el-icon>
                        更换头像
                      </el-button>
                    </el-upload>
                    <el-button
                      v-if="user?.avatar"
                      size="small"
                      type="danger"
                      @click="deleteAvatar"
                    >
                      删除头像
                    </el-button>
                  </div>
                </div>
              </div>

              <div class="info-section">
                <el-form
                  ref="profileFormRef"
                  :model="profileForm"
                  :rules="profileRules"
                  label-width="100px"
                >
                  <el-form-item label="用户名">
                    <el-input
                      v-model="profileForm.userName"
                      disabled
                      style="width: 300px"
                    />
                    <div class="form-tip">用户名不可修改</div>
                  </el-form-item>

                  <el-form-item label="邮箱" prop="email">
                    <el-input
                      v-model="profileForm.email"
                      style="width: 300px"
                    />
                  </el-form-item>

                  <el-form-item label="用户角色">
                    <el-tag :type="getRoleTagType(user?.role)">
                      {{ getRoleDisplayName(user?.role) }}
                    </el-tag>
                  </el-form-item>

                  <el-form-item label="注册时间">
                    <span>{{ formatDate(user?.created_at) }}</span>
                  </el-form-item>

                  <el-form-item>
                    <el-button
                      type="primary"
                      :loading="updating"
                      @click="updateProfile"
                    >
                      保存修改
                    </el-button>
                  </el-form-item>
                </el-form>
              </div>
            </div>
          </el-tab-pane>

          <!-- 我的文章 -->
          <el-tab-pane label="我的文章" name="articles">
            <div class="my-articles">
              <div class="articles-header">
                <h3>我的文章</h3>
                <el-button type="primary" @click="$router.push('/articles/create')">
                  <el-icon><Plus /></el-icon>
                  写新文章
                </el-button>
              </div>

              <div v-loading="articlesLoading" class="articles-list">
                <el-table
                  :data="userArticles"
                  style="width: 100%"
                  :default-sort="{prop: 'created_at', order: 'descending'}"
                >
                  <el-table-column prop="articleName" label="标题" width="300">
                    <template #default="scope">
                      <router-link
                        :to="`/articles/${scope.row.article_id}`"
                        class="article-link"
                      >
                        {{ scope.row.articleName }}
                      </router-link>
                    </template>
                  </el-table-column>

                  <el-table-column prop="tag" label="标签" width="100">
                    <template #default="scope">
                      <el-tag v-if="scope.row.tag" size="small">
                        {{ scope.row.tag }}
                      </el-tag>
                      <span v-else>-</span>
                    </template>
                  </el-table-column>

                  <el-table-column prop="status" label="状态" width="100">
                    <template #default="scope">
                      <el-tag :type="scope.row.status === 'published' ? 'success' : 'info'">
                        {{ scope.row.status === 'published' ? '已发布' : '草稿' }}
                      </el-tag>
                    </template>
                  </el-table-column>

                  <el-table-column prop="view_count" label="阅读量" width="100" sortable />

                  <el-table-column prop="created_at" label="创建时间" width="150" sortable>
                    <template #default="scope">
                      {{ formatDate(scope.row.created_at) }}
                    </template>
                  </el-table-column>

                  <el-table-column label="操作" width="150">
                    <template #default="scope">
                      <el-button
                        type="text"
                        size="small"
                        @click="$router.push(`/articles/${scope.row.article_id}/edit`)"
                      >
                        编辑
                      </el-button>
                      <el-button
                        type="text"
                        size="small"
                        style="color: #f56c6c"
                        @click="deleteArticle(scope.row)"
                      >
                        删除
                      </el-button>
                    </template>
                  </el-table-column>
                </el-table>
              </div>
            </div>
          </el-tab-pane>
        </el-tabs>
      </el-card>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { useAuth } from '@/composables/useAuth.js'
import { articleAPI } from '@/api/article.js'
import { Upload, Plus } from '@element-plus/icons-vue'

const { user, updateUser, uploadAvatar, fetchUserInfo } = useAuth()

const activeTab = ref('basic')
const profileFormRef = ref()
const updating = ref(false)
const articlesLoading = ref(false)
const userArticles = ref([])

const profileForm = reactive({
  userName: '',
  email: ''
})

const profileRules = {
  email: [
    { required: true, message: '请输入邮箱地址', trigger: 'blur' },
    { type: 'email', message: '请输入正确的邮箱格式', trigger: 'blur' }
  ]
}

// 获取用户文章
const fetchUserArticles = async () => {
  articlesLoading.value = true
  try {
    // 根据用户角色调用不同的API
    let response
    if (user.value?.role === 'reader') {
      // 读者只能看到自己的已发布文章
      response = await articleAPI.getPublicArticles({
        limit: 100
      })
      // 筛选当前用户的已发布文章
      userArticles.value = response.filter(
        article => article.user_id === user.value?.user_id
      ) || []
    } else {
      // 博主和管理员可以看到自己的所有文章
      response = await articleAPI.getArticles({
        limit: 100
      })
      // 筛选当前用户的文章
      userArticles.value = response.filter(
        article => article.user_id === user.value?.user_id
      ) || []
    }
  } catch (error) {
    console.error('获取用户文章失败:', error)
    ElMessage.error('获取文章列表失败')
  } finally {
    articlesLoading.value = false
  }
}

// 更新个人信息
const updateProfile = async () => {
  try {
    await profileFormRef.value.validate()

    updating.value = true
    const result = await updateUser({
      email: profileForm.email
    })

    if (result.success) {
      ElMessage.success('个人信息更新成功')
    } else {
      ElMessage.error(result.error)
    }
  } catch (error) {
    console.error('更新个人信息失败:', error)
  } finally {
    updating.value = false
  }
}

// 处理头像上传
const handleAvatarChange = async (file) => {
  try {
    const result = await uploadAvatar(file.raw)
    if (result.success) {
      ElMessage.success('头像上传成功')
      await fetchUserInfo() // 重新获取用户信息
    } else {
      ElMessage.error(result.error)
    }
  } catch (error) {
    console.error('头像上传失败:', error)
    ElMessage.error('头像上传失败')
  }
}

// 删除头像
const deleteAvatar = async () => {
  try {
    await ElMessageBox.confirm('确定要删除头像吗？', '确认删除', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })

    // 这里需要后端API支持删除头像
    // 暂时使用上传空头像的方式
    const result = await updateUser({ avatar: null })
    if (result.success) {
      ElMessage.success('头像删除成功')
      await fetchUserInfo()
    } else {
      ElMessage.error(result.error)
    }
  } catch (error) {
    if (error !== 'cancel') {
      console.error('删除头像失败:', error)
    }
  }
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
    fetchUserArticles()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('删除文章失败:', error)
      ElMessage.error('删除文章失败')
    }
  }
}

// 获取角色显示名称
const getRoleDisplayName = (role) => {
  const roleMap = {
    admin: '管理员',
    blogger: '博主',
    reader: '读者'
  }
  return roleMap[role] || role
}

// 获取角色标签类型
const getRoleTagType = (role) => {
  const typeMap = {
    admin: 'danger',
    blogger: 'success',
    reader: ''
  }
  return typeMap[role] || ''
}

// 格式化日期
const formatDate = (dateString) => {
  if (!dateString) return ''
  const date = new Date(dateString)
  return date.toLocaleString('zh-CN')
}

// 初始化
onMounted(() => {
  profileForm.userName = user.value?.userName || ''
  profileForm.email = user.value?.email || ''
  fetchUserArticles()
})
</script>

<style scoped>
.profile {
  max-width: 1000px;
  margin: 0 auto;
}

.profile-container {
  margin-bottom: 20px;
}

.profile-basic {
  display: flex;
  gap: 40px;
  flex-wrap: wrap;
}

.avatar-section {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 20px;
}

.avatar-display {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 15px;
}

.avatar-actions {
  display: flex;
  gap: 10px;
}

.info-section {
  flex: 1;
  min-width: 300px;
}

.form-tip {
  font-size: 0.85rem;
  color: #909399;
  margin-top: 5px;
}

.my-articles {
  margin-top: 20px;
}

.articles-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.articles-header h3 {
  margin: 0;
  color: #303133;
}

.articles-list {
  margin-top: 20px;
}

.article-link {
  color: #409eff;
  text-decoration: none;
}

.article-link:hover {
  text-decoration: underline;
}

@media (max-width: 768px) {
  .profile-basic {
    flex-direction: column;
    align-items: center;
  }

  .articles-header {
    flex-direction: column;
    gap: 15px;
    align-items: stretch;
  }
}
</style>