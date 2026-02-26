<template>
  <div class="admin-users" v-loading="loading">
    <div class="admin-container">
      <el-card shadow="never">
        <template #header>
          <h2>用户管理</h2>
        </template>

        <!-- 用户列表 -->
        <el-table
          :data="users"
          style="width: 100%"
          :default-sort="{prop: 'created_at', order: 'descending'}"
        >
          <el-table-column prop="user_id" label="ID" width="80" sortable />

          <el-table-column prop="userName" label="用户名" width="150" />

          <el-table-column prop="email" label="邮箱" width="200" />

          <el-table-column prop="role" label="角色" width="100">
            <template #default="scope">
              <el-tag :type="getRoleTagType(scope.row.role)">
                {{ getRoleDisplayName(scope.row.role) }}
              </el-tag>
            </template>
          </el-table-column>

          <el-table-column prop="status" label="状态" width="100">
            <template #default="scope">
              <el-tag :type="scope.row.status === 'active' ? 'success' : 'danger'">
                {{ scope.row.status === 'active' ? '正常' : '禁用' }}
              </el-tag>
            </template>
          </el-table-column>

          <el-table-column prop="created_at" label="注册时间" width="150" sortable>
            <template #default="scope">
              {{ formatDate(scope.row.created_at) }}
            </template>
          </el-table-column>

          <el-table-column prop="updated_at" label="最后更新" width="150" sortable>
            <template #default="scope">
              {{ formatDate(scope.row.updated_at) }}
            </template>
          </el-table-column>

          <el-table-column label="操作" width="150">
            <template #default="scope">
              <el-button
                v-if="scope.row.status === 'active'"
                type="warning"
                size="small"
                @click="changeUserStatus(scope.row, 'inactive')"
              >
                禁用
              </el-button>
              <el-button
                v-else
                type="success"
                size="small"
                @click="changeUserStatus(scope.row, 'active')"
              >
                启用
              </el-button>
            </template>
          </el-table-column>
        </el-table>

        <!-- 分页 -->
        <div class="pagination">
          <el-pagination
            v-model:current-page="currentPage"
            v-model:page-size="pageSize"
            :page-sizes="[10, 20, 50]"
            :total="total"
            layout="total, sizes, prev, pager, next, jumper"
            @size-change="handleSizeChange"
            @current-change="handleCurrentChange"
          />
        </div>
      </el-card>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { adminAPI } from '@/api/tag.js'

const loading = ref(false)
const users = ref([])
const total = ref(0)
const currentPage = ref(1)
const pageSize = ref(10)

// 获取用户列表
const fetchUsers = async () => {
  loading.value = true
  try {
    const params = {
      page: currentPage.value,
      size: pageSize.value
    }

    const response = await adminAPI.getUsers(params)
    users.value = response.users || []
    total.value = response.total || 0
  } catch (error) {
    console.error('获取用户列表失败:', error)
    ElMessage.error('获取用户列表失败')
  } finally {
    loading.value = false
  }
}

// 改变用户状态
const changeUserStatus = async (user, newStatus) => {
  try {
    const action = newStatus === 'active' ? '启用' : '禁用'
    await ElMessageBox.confirm(
      `确定要${action}用户"${user.userName}"吗？`,
      '确认操作',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )

    await adminAPI.updateUserStatus(user.user_id, { status: newStatus })
    ElMessage.success(`${action}用户成功`)
    fetchUsers()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('更新用户状态失败:', error)
      ElMessage.error('更新用户状态失败')
    }
  }
}

// 处理页面大小变化
const handleSizeChange = (newSize) => {
  pageSize.value = newSize
  currentPage.value = 1
  fetchUsers()
}

// 处理页码变化
const handleCurrentChange = (newPage) => {
  currentPage.value = newPage
  fetchUsers()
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
  fetchUsers()
})
</script>

<style scoped>
.admin-users {
  max-width: 1200px;
  margin: 0 auto;
}

.admin-container {
  margin-bottom: 20px;
}

.pagination {
  display: flex;
  justify-content: center;
  margin-top: 30px;
}
</style>