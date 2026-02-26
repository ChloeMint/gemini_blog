<template>
  <div class="article-editor">
    <div class="editor-container">
      <el-card shadow="never">
        <template #header>
          <div class="editor-header">
            <h2>{{ isEdit ? '编辑文章' : '写文章' }}</h2>
            <div class="header-actions">
              <el-button @click="cancel">取消</el-button>
              <el-button
                type="primary"
                :loading="saving"
                @click="saveArticle"
              >
                {{ isEdit ? '更新' : '发布' }}
              </el-button>
            </div>
          </div>
        </template>

        <el-form
          ref="articleFormRef"
          :model="articleForm"
          :rules="articleRules"
          label-width="80px"
        >
          <el-form-item label="标题" prop="articleName">
            <el-input
              v-model="articleForm.articleName"
              placeholder="请输入文章标题"
              maxlength="200"
              show-word-limit
            />
          </el-form-item>

          <el-form-item label="标签" prop="tag">
            <el-select
              v-model="articleForm.tag"
              placeholder="选择文章标签"
              style="width: 200px"
            >
              <el-option
                v-for="tag in tags"
                :key="tag.tag_id"
                :label="tag.tag_name"
                :value="tag.tag_name"
              />
            </el-select>
          </el-form-item>

          <el-form-item label="内容" prop="content">
            <el-input
              v-model="articleForm.content"
              type="textarea"
              placeholder="请输入文章内容..."
              :rows="20"
              maxlength="10000"
              show-word-limit
            />
          </el-form-item>

          <el-form-item label="状态">
            <el-radio-group v-model="articleForm.status">
              <el-radio label="draft">草稿</el-radio>
              <el-radio label="published">发布</el-radio>
            </el-radio-group>
          </el-form-item>
        </el-form>
      </el-card>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import { useAuth } from '@/composables/useAuth.js'
import { articleAPI } from '@/api/article.js'
import { tagAPI } from '@/api/tag.js'

const router = useRouter()
const route = useRoute()
const { user } = useAuth()

const articleFormRef = ref()
const saving = ref(false)
const tags = ref([])
const isEdit = ref(false)
const articleId = route.params.id ? parseInt(route.params.id) : null

const articleForm = reactive({
  articleName: '',
  content: '',
  tag: '',
  status: 'draft'
})

const articleRules = {
  articleName: [
    { required: true, message: '请输入文章标题', trigger: 'blur' },
    { min: 1, max: 200, message: '标题长度在1到200个字符', trigger: 'blur' }
  ],
  content: [
    { required: true, message: '请输入文章内容', trigger: 'blur' },
    { min: 10, message: '文章内容至少10个字符', trigger: 'blur' }
  ]
}

// 获取标签列表
const fetchTags = async () => {
  try {
    const response = await tagAPI.getTags()
    tags.value = response || []
  } catch (error) {
    console.error('获取标签失败:', error)
  }
}

// 获取文章数据（编辑模式）
const fetchArticle = async () => {
  try {
    const response = await articleAPI.getArticle(articleId)
    articleForm.articleName = response.articleName
    articleForm.content = response.content
    articleForm.tag = response.tag
    articleForm.status = response.status
  } catch (error) {
    console.error('获取文章失败:', error)
    ElMessage.error('获取文章失败')
    router.push('/articles')
  }
}

// 保存文章
const saveArticle = async () => {
  try {
    await articleFormRef.value.validate()

    saving.value = true
    const articleData = { ...articleForm }

    if (isEdit.value) {
      await articleAPI.updateArticle(articleId, articleData)
      ElMessage.success('文章更新成功')
    } else {
      await articleAPI.createArticle(articleData)
      ElMessage.success('文章发布成功')
    }

    router.push('/articles')
  } catch (error) {
    if (error !== 'validation') {
      console.error('保存文章失败:', error)
      ElMessage.error(isEdit.value ? '更新文章失败' : '发布文章失败')
    }
  } finally {
    saving.value = false
  }
}

// 取消编辑
const cancel = () => {
  router.push('/articles')
}

// 初始化
onMounted(() => {
  fetchTags()

  if (articleId) {
    isEdit.value = true
    fetchArticle()
  }
})
</script>

<style scoped>
.article-editor {
  max-width: 1000px;
  margin: 0 auto;
}

.editor-container {
  margin-bottom: 20px;
}

.editor-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.editor-header h2 {
  margin: 0;
  color: #303133;
}

.header-actions {
  display: flex;
  gap: 10px;
}

@media (max-width: 768px) {
  .editor-header {
    flex-direction: column;
    gap: 15px;
    align-items: stretch;
  }

  .header-actions {
    justify-content: flex-end;
  }
}
</style>