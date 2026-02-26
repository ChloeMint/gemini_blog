import { useAuth } from '@/composables/useAuth.js'

export const setupRouterGuard = (router) => {
  router.beforeEach(async (to, from, next) => {
    const { isAuthenticated, isAdmin, initAuth } = useAuth()

    // 初始化认证状态
    await initAuth()

    // 检查是否需要认证
    if (to.meta.requiresAuth && !isAuthenticated.value) {
      next('/login')
      return
    }

    // 检查是否需要管理员权限
    if (to.meta.requiresAdmin && !isAdmin.value) {
      next('/')
      return
    }

    next()
  })
}