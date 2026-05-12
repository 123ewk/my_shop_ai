import { createRouter, createWebHistory } from 'vue-router'
import { verifyToken } from '../api/index.js'
import store from '../store/index.js'

const routes = [
  {
    path: '/login',
    name: 'login',
    component: () => import('../views/LoginView.vue')
  },
  {
    path: '/register',
    name: 'register',
    component: () => import('../views/RegisterView.vue')
  },
  {
    path: '/',
    component: () => import('../views/LayoutView.vue'),
    meta: { requiresAuth: true },
    children: [
      {
        path: '',
        name: 'home',
        component: () => import('../views/HomeView.vue'),
        meta: { requiresAuth: true }
      },
      {
        path: '/menu/users/list',
        name: 'user-list',
        component: () => import('../views/UserListView.vue'),
        meta: { requiresAuth: true, requiresLevel: [0, 1] }
      },
      {
        path: '/menu/users/my_info',
        name: 'user-info',
        component: () => import('../views/MyInfoView.vue'),
        meta: { requiresAuth: true, requiresLevel: [0, 1] }
      },
      {
        path: '/menu/access/details',
        name: 'role-list',
        component: () => import('../views/RoleListView.vue'),
        meta: { requiresAuth: true, requiresLevel: [0, 1] }
      },
      {
        path: '/menu/team_invite',
        name: 'team-invite',
        component: () => import('../views/TeamInviteView.vue'),
        meta: { requiresAuth: true, requiresLevel: [0, 1] }
      },
      {
        path: '/menu/goods/classify',
        name: 'goods-classify',
        component: () => import('../views/GoodsClassifyView.vue'),
        meta: { requiresAuth: true, requiresLevel: [0, 1] }
      },
      {
        path: '/menu/goods/list',
        name: 'goods-list',
        component: () => import('../views/GoodsListView.vue'),
        meta: { requiresAuth: true, requiresLevel: [0, 1] }
      },
      {
        path: '/menu/order/list',
        name: 'order-list',
        component: () => import('../views/OrdersView.vue'),
        meta: { requiresAuth: true, requiresLevel: [0, 1] }
      },
      {
        path: '/menu/data_analytics/details',
        name: 'data-view',
        component: () => import('../views/DataView.vue'),
        meta: { requiresAuth: true, requiresLevel: [0, 1] }
      },
      {
        path: '/menu/agent_chat',
        name: 'agent-chat',
        component: () => import('../views/AgentChatView.vue'),
        meta: { requiresAuth: true, requiresLevel: [0, 1] }
      },
    ]
  }
]

const router = createRouter({
    history: createWebHistory(process.env.BASE_URL),
    routes,
    scrollBehavior(to, from, savedPosition) {
        if (savedPosition) {
            return savedPosition
        }
        if (to.hash) {
            return { el: to.hash, behavior: 'smooth' }
        }
        return { top: 0, left: 0, behavior: 'instant' }
    }
})

/**
 * 同步用户权限信息到本地存储和Vuex
 * @param {Object} userData - 后端返回的用户数据
 */
const syncUserPermission = (userData) => {
    if (!userData || userData.level === undefined) return
    
    const localLevel = parseInt(localStorage.getItem('level'))
    const serverLevel = userData.level
    
    if (localLevel !== serverLevel) {
        localStorage.setItem('level', String(serverLevel))
        const userStr = localStorage.getItem('user')
        let user = userStr ? JSON.parse(userStr) : {}
        user.level = serverLevel
        if (userData.username) user.username = userData.username
        if (userData.nick_name) user.nick_name = userData.nick_name
        localStorage.setItem('user', JSON.stringify(user))
        store.dispatch('setUser', user)
    }
}

/**
 * 全局前置守卫
 * 功能：在访问需要认证的页面前，验证token是否有效
 * 如果token不存在或已过期，则重定向到登录页面
 * 无权限用户(level不为0或1)只能访问首页
 */
router.beforeEach(async (to, from, next) => {
    const token = localStorage.getItem('token')
    const level = localStorage.getItem('level')
    
    if (to.meta.requiresAuth) {
        if (!token) {
            next({
                path: '/login',
                query: { 
                    redirect: to.fullPath,
                    reason: 'no_token'
                }
            })
            return
        }
        
        try {
            const response = await verifyToken()
            if (response && response.data) {
                syncUserPermission(response.data)
            }
            const currentLevel = parseInt(localStorage.getItem('level'))
            if (to.meta.requiresLevel && !to.meta.requiresLevel.includes(currentLevel)) {
                if (currentLevel === 0 || currentLevel === 1) {
                    next()
                } else {
                    next({
                        path: '/',
                        query: { 
                            reason: 'no_permission'
                        }
                    })
                    return
                }
            }
            next()
        } catch (error) {
            console.log('token验证失败，请重新登录')
            localStorage.removeItem('token')
            localStorage.removeItem('level')
            localStorage.removeItem('user')
            next({
                path: '/login',
                query: { 
                    redirect: to.fullPath,
                    reason: 'token_expired'
                }
            })
        }
    } else {
        if (token && to.path === '/login') {
            try {
                const response = await verifyToken()
                if (response && response.data) {
                    syncUserPermission(response.data)
                }
                next('/')
            } catch (error) {
                localStorage.removeItem('token')
                localStorage.removeItem('level')
                localStorage.removeItem('user')
                next()
            }
        } else {
            next()
        }
    }
})

export default router
