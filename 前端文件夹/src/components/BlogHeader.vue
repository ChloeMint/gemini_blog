<template>
  <el-menu
    :default-active="activeIndex"
    class="nav-menu"
    mode="horizontal"
    @select="handleSelect"
  >
    <!-- Logo和网站名称 -->
    <div class="nav-brand">
      <h2>个人博客</h2>
    </div>

    <!-- 导航菜单 -->
    <el-menu-item index="/">首页</el-menu-item>
    <el-menu-item index="/articles">文章列表</el-menu-item>

    <!-- 用户菜单 -->
    <div class="nav-right">
      <!-- 未登录状态 -->
      <template v-if="!isAuthenticated">
        <el-button type="text" @click="$router.push('/login')">登录</el-button>
        <el-button type="primary" @click="$router.push('/register')">注册</el-button>
      </template>

      <!-- 已登录状态 -->
      <template v-else>
        <el-dropdown @command="handleUserCommand">
          <span class="user-info">
            <el-avatar
              :size="32"
              :src="user?.avatar ? `/api/uploads/avatars/${user.avatar}` : undefined"
            >
              {{ user?.userName?.charAt(0)?.toUpperCase() }}
            </el-avatar>
            <span class="username">{{ user?.userName }}</span>
            <el-icon><arrow-down /></el-icon>
          </span>
          <template #dropdown>
            <el-dropdown-menu>
              <el-dropdown-item command="profile">个人中心</el-dropdown-item>
              <el-dropdown-item command="create-article" v-if="user?.role !== 'reader'">
                写文章
              </el-dropdown-item>
              <el-dropdown-item command="admin" v-if="isAdmin">用户管理</el-dropdown-item>
              <el-dropdown-item command="logout" divided>退出登录</el-dropdown-item>
            </el-dropdown-menu>
          </template>
        </el-dropdown>
      </template>
    </div>
  </el-menu>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useAuth } from '@/composables/useAuth.js'
import { ArrowDown } from '@element-plus/icons-vue'

const router = useRouter()
const route = useRoute()
const { user, isAuthenticated, isAdmin, logout, initAuth } = useAuth()

const activeIndex = computed(() => {
  if (route.path.startsWith('/articles')) {
    return '/articles'
  }
  return '/'
})

// 处理菜单选择
const handleSelect = (key) => {
  router.push(key)
}

// 处理用户菜单命令
const handleUserCommand = (command) => {
  switch (command) {
    case 'profile':
      router.push('/profile')
      break
    case 'create-article':
      router.push('/articles/create')
      break
    case 'admin':
      router.push('/admin/users')
      break
    case 'logout':
      logout()
      router.push('/')
      break
  }
}

// 初始化
onMounted(() => {
  initAuth()
})
</script>

<style scoped>
.nav-menu {
  display: flex;
  align-items: center;
  justify-content: space-between;
  border-bottom: none;
  height: 60px;
}

.nav-brand {
  display: flex;
  align-items: center;
  margin-right: 50px;
}

.nav-brand h2 {
  color: white;
  margin: 0;
  font-size: 24px;
  font-weight: bold;
}

.nav-right {
  display: flex;
  align-items: center;
  gap: 20px;
}

.user-info {
  display: flex;
  align-items: center;
  gap: 8px;
  color: white;
  cursor: pointer;
  padding: 8px 12px;
  border-radius: 4px;
  transition: all 0.3s;
  box-shadow: inset 0 0 0 1px transparent;
}

.user-info:hover {
  background-color: rgba(255, 255, 255, 0.1);
  box-shadow: inset 0 0 0 1px rgba(0, 0, 0, 0.3);
}

.username {
  font-weight: 500;
  font-size: 14px;
  color: #333;
  max-width: 100px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
</style>