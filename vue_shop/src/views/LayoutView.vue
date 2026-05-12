<template>
    <div class="layout-container">
        <header class="top-header">
            <div class="header-left">
                <img src="../assets/logo.png" class="system-logo" alt="logo">
                <h1 class="system-title">电商后台管理系统</h1>
            </div>
            <div class="header-right">
                <button v-if="!user?.team_id" class="register-team-btn" @click="showRegisterTeamModal = true">注册团队</button>
                <button v-if="!user?.team_id" class="join-team-btn" @click="showApplyTeamModal = true">申请加入团队</button>
                <div class="message-center-btn" @click="goToMessageCenter" title="消息中心">
                    <svg viewBox="0 0 24 24" width="20" height="20" stroke="currentColor" stroke-width="2" fill="none">
                        <path d="M18 8A6 6 0 0 0 6 8c0 7-3 9-3 9h18s-3-2-3-9"></path>
                        <path d="M13.73 21a2 2 0 0 1-3.46 0"></path>
                    </svg>
                    <span v-if="unreadCount > 0" class="message-badge" :class="{ 'badge-dot': unreadCount === 1, 'badge-pulse': unreadCount > 0 }">
                        {{ unreadCount > 99 ? '99+' : unreadCount }}
                    </span>
                </div>
                <div class="user-avatar" @click="goToMyInfo" :title="user?.username || '用户'">
                    <img v-if="userAvatar" :src="userAvatar" alt="用户头像" class="avatar-img">
                    <div v-else class="avatar-placeholder">
                        {{ avatarPlaceholder }}
                    </div>
                </div>
                <button class="logout-btn" @click="handleLogout">退出</button>
            </div>
        </header>
        
        <div class="main-container">
            <aside class="sidebar" v-if="!isNoPermission">
                <nav class="sidebar-nav">
                    <div class="sidebar-header">
                        <span class="sidebar-title">导航菜单</span>
                    </div>
                    <ul class="nav-menu">
                        <li class="nav-item home-item">
                            <router-link to="/" class="nav-link" :class="{ 'router-link-active': $route.path === '/' }">
                                <span class="nav-content">
                                    <span class="nav-icon" v-html="getSvgIcon('home')"></span>
                                    <span class="nav-text">首页</span>
                                </span>
                            </router-link>
                        </li>
                        <li class="nav-item">
                            <router-link to="/menu/agent_chat" class="nav-link" :class="{ 'router-link-active': $route.path === '/menu/agent_chat' }">
                                <span class="nav-content">
                                    <span class="nav-icon" v-html="getSvgIcon('AI 智能助手')"></span>
                                    <span class="nav-text">AI 智能助手</span>
                                </span>
                            </router-link>
                        </li>
                        <li
                            v-for="menu in menuList" 
                            :key="menu.id" 
                            class="nav-item"
                            :class="{ active: isMenuActive(menu) }"
                        >
                            <a href="#" class="nav-link" @click.prevent="toggleMenu(menu.id)">
                                <span class="nav-content">
                                    <span class="nav-icon" v-html="getSvgIcon(menu.name)"></span>
                                    <span class="nav-text">{{ menu.name }}</span>
                                </span>
                                <span v-if="menu.children && menu.children.length" class="submenu-arrow" :class="{ expanded: expandedMenus.includes(menu.id) }">
                                    <svg viewBox="0 0 24 24" width="16" height="16" stroke="currentColor" stroke-width="2" fill="none">
                                        <polyline points="6 9 12 15 18 9"></polyline>
                                    </svg>
                                </span>
                            </a>
                            <transition name="submenu">
                                <ul v-if="expandedMenus.includes(menu.id) && menu.children && menu.children.length" class="nav-submenu">
                                    <li 
                                        v-for="child in menu.children" 
                                        :key="child.id" 
                                        class="nav-subitem"
                                        :class="{ active: $route.path === child.path }"
                                    >
                                        <router-link :to="child.path" class="nav-sublink">
                                            <span class="nav-icon" v-html="getSvgIcon(child.name)"></span>
                                            <span class="nav-text">{{ child.name }}</span>
                                        </router-link>
                                    </li>
                                </ul>
                            </transition>
                        </li>
                    </ul>
                </nav>
            </aside>
            
            <main class="main-content">
                <router-view />
            </main>
        </div>

        <div v-if="showRegisterTeamModal" class="modal-overlay" @click="closeRegisterTeamModal">
            <div class="modal-content register-team-modal" @click.stop>
                <div class="modal-header">
                    <h3>注册团队</h3>
                    <button class="close-btn" @click="closeRegisterTeamModal">×</button>
                </div>
                <div class="modal-body">
                    <div class="register-team-icon">
                        <svg viewBox="0 0 24 24" width="48" height="48" stroke="currentColor" stroke-width="1.5" fill="none">
                            <path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"></path>
                            <circle cx="9" cy="7" r="4"></circle>
                            <path d="M23 21v-2a4 4 0 0 0-3-3.87"></path>
                            <path d="M16 3.13a4 4 0 0 1 0 7.75"></path>
                        </svg>
                    </div>
                    <p class="register-team-desc">创建团队后，您将成为该团队的超级管理员</p>
                    <div class="form-item">
                        <label class="form-label">团队名称 <span class="required">*</span></label>
                        <input 
                            type="text" 
                            v-model="teamForm.name"
                            placeholder="请输入团队名称" 
                            class="form-input"
                            maxlength="64"
                        >
                        <div v-if="teamErrors.name" class="error-text">{{ teamErrors.name }}</div>
                    </div>
                    <div class="form-item">
                        <label class="form-label">团队描述</label>
                        <textarea 
                            v-model="teamForm.description"
                            placeholder="请输入团队描述（可选）" 
                            class="form-textarea"
                            rows="3"
                            maxlength="256"
                        ></textarea>
                    </div>
                </div>
                <div class="modal-footer">
                    <button class="cancel-btn" @click="closeRegisterTeamModal">取消</button>
                    <button class="confirm-btn" @click="handleRegisterTeam" :disabled="registerTeamLoading">
                        {{ registerTeamLoading ? '创建中...' : '创建团队' }}
                    </button>
                </div>
            </div>
        </div>
        
        <div v-if="showRegisterTeamSuccessModal" class="modal-overlay" @click="closeRegisterTeamSuccessModal">
            <div class="modal-content" @click.stop>
                <div class="modal-header">
                    <h3>提示</h3>
                    <button class="close-btn" @click="closeRegisterTeamSuccessModal">×</button>
                </div>
                <div class="modal-body">
                    <div class="success-icon pulse-animation">
                        <svg viewBox="0 0 24 24" width="48" height="48" stroke="#52c41a" stroke-width="2" fill="none">
                            <path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"></path>
                            <polyline points="22 4 12 14.01 9 11.01"></polyline>
                        </svg>
                    </div>
                    <p class="success-message">团队创建成功！您已成为该团队的超级管理员</p>
                </div>
                <div class="modal-footer">
                    <button class="confirm-btn" @click="closeRegisterTeamSuccessModal">确定</button>
                </div>
            </div>
        </div>

        <div v-if="showApplyTeamModal" class="modal-overlay" @click="closeApplyTeamModal">
            <div class="modal-content apply-team-modal" @click.stop>
                <div class="modal-header">
                    <h3>申请加入团队</h3>
                    <button class="close-btn" @click="closeApplyTeamModal">×</button>
                </div>
                <div class="modal-body">
                    <div class="apply-team-icon">
                        <svg viewBox="0 0 24 24" width="48" height="48" stroke="currentColor" stroke-width="1.5" fill="none">
                            <path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"></path>
                            <circle cx="9" cy="7" r="4"></circle>
                            <path d="M23 21v-2a4 4 0 0 0-3-3.87"></path>
                            <path d="M16 3.13a4 4 0 0 1 0 7.75"></path>
                        </svg>
                    </div>
                    <p class="apply-team-desc">输入团队名称提交申请，等待管理员审核</p>
                    
                    <div class="form-item">
                        <label class="form-label">团队名称 <span class="required">*</span></label>
                        <input 
                            type="text" 
                            v-model="applyTeamForm.team_name"
                            placeholder="请输入要加入的团队名称" 
                            class="form-input"
                            maxlength="64"
                        >
                        <div v-if="applyTeamErrors.team_name" class="error-text">{{ applyTeamErrors.team_name }}</div>
                    </div>
                    
                    <div class="form-item">
                        <label class="form-label">期望权限等级 <span class="required">*</span></label>
                        <div class="level-options">
                            <div 
                                class="level-option"
                                :class="{ selected: applyTeamForm.expected_level === 0 }"
                                @click="applyTeamForm.expected_level = 0"
                            >
                                <div class="level-radio"></div>
                                <span class="level-text">0级（管理员）</span>
                            </div>
                            <div 
                                class="level-option"
                                :class="{ selected: applyTeamForm.expected_level === 1 }"
                                @click="applyTeamForm.expected_level = 1"
                            >
                                <div class="level-radio"></div>
                                <span class="level-text">1级（普通用户）</span>
                            </div>
                            <div 
                                class="level-option"
                                :class="{ selected: applyTeamForm.expected_level !== 0 && applyTeamForm.expected_level !== 1 }"
                                @click="applyTeamForm.expected_level = 2"
                            >
                                <div class="level-radio"></div>
                                <span class="level-text">其他级</span>
                            </div>
                        </div>
                        <div v-if="applyTeamForm.expected_level !== 0 && applyTeamForm.expected_level !== 1" class="custom-level-input">
                            <input 
                                type="number" 
                                v-model.number="applyTeamForm.expected_level"
                                min="2"
                                max="10"
                                placeholder="请输入等级(2-10)"
                                class="form-input"
                            >
                        </div>
                        <div v-if="applyTeamErrors.expected_level" class="error-text">{{ applyTeamErrors.expected_level }}</div>
                    </div>
                    
                    <div class="form-item">
                        <label class="form-label">申请留言</label>
                        <textarea 
                            v-model="applyTeamForm.message"
                            placeholder="请输入申请留言（可选）" 
                            class="form-textarea"
                            rows="3"
                            maxlength="256"
                        ></textarea>
                    </div>
                </div>
                <div class="modal-footer">
                    <button class="cancel-btn" @click="closeApplyTeamModal">取消</button>
                    <button class="confirm-btn" @click="handleApplyTeam" :disabled="applyTeamLoading">
                        {{ applyTeamLoading ? '提交中...' : '提交申请' }}
                    </button>
                </div>
            </div>
        </div>

        <div v-if="showApplyTeamSuccessModal" class="modal-overlay" @click="closeApplyTeamSuccessModal">
            <div class="modal-content" @click.stop>
                <div class="modal-header">
                    <h3>提示</h3>
                    <button class="close-btn" @click="closeApplyTeamSuccessModal">×</button>
                </div>
                <div class="modal-body">
                    <div class="success-icon pulse-animation">
                        <svg viewBox="0 0 24 24" width="48" height="48" stroke="#52c41a" stroke-width="2" fill="none">
                            <path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"></path>
                            <polyline points="22 4 12 14.01 9 11.01"></polyline>
                        </svg>
                    </div>
                    <p class="success-message">申请已提交，请等待团队管理员审核</p>
                </div>
                <div class="modal-footer">
                    <button class="confirm-btn" @click="closeApplyTeamSuccessModal">确定</button>
                </div>
            </div>
        </div>
    </div>
</template>

<script setup>
import { ref, onMounted, computed, reactive, watch, onUnmounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useStore } from 'vuex'
import { getMenus, registerTeam, applyToTeam, getPendingInviteCount } from '../api/index'

const router = useRouter()
const route = useRoute()
const store = useStore()

const showRegisterTeamModal = ref(false)
const showRegisterTeamSuccessModal = ref(false)
const registerTeamLoading = ref(false)

const showApplyTeamModal = ref(false)
const showApplyTeamSuccessModal = ref(false)
const applyTeamLoading = ref(false)

const teamForm = reactive({
    name: '',
    description: ''
})

const teamErrors = reactive({
    name: ''
})

const applyTeamForm = reactive({
    team_name: '',
    expected_level: 1,
    message: ''
})

const applyTeamErrors = reactive({
    team_name: '',
    expected_level: ''
})

const user = computed(() => store.getters.user)
const userLevel = computed(() => store.getters.userLevel)
const menuList = computed(() => store.getters.menuList)
const expandedMenus = computed(() => store.getters.expandedMenus)
const isNoPermission = computed(() => userLevel.value !== 0 && userLevel.value !== 1)

const unreadCount = ref(0)
const refreshTimer = ref(null)

/**
 * 获取未处理的邀请数量
 */
const fetchUnreadCount = async () => {
    try {
        const res = await getPendingInviteCount()
        
        console.log('=== 获取未读消息数据 ===', res)
        console.log('res.data:', res.data)
        
        // 响应拦截器已经解包，res 就是 {msg: "...", status: 200, data: {...}}
        // 所以直接访问 res.data 即可
        if (res && res.data && typeof res.data === 'object' && res.data.count !== undefined) {
            unreadCount.value = res.data.count
            console.log('未读消息数量:', unreadCount.value)
        } else {
            console.log('返回数据格式异常:', res)
            unreadCount.value = 0
        }
    } catch (error) {
        console.error('获取未读消息数量失败:', error)
    }
}

/**
 * 跳转到消息中心页面
 * 跳转后重置未读数量
 */
const goToMessageCenter = () => {
    // 跳转前重置未读数量
    unreadCount.value = 0
    // 清除定时器
    if (refreshTimer.value) {
        clearInterval(refreshTimer.value)
        refreshTimer.value = null
    }
    router.push('/menu/team_invite')
}

/**
 * SVG 图标映射表
 */
const svgIcons = {
    'home': '<svg viewBox="0 0 24 24" width="18" height="18" stroke="currentColor" stroke-width="2" fill="none"><path d="M3 9l9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"></path><polyline points="9 22 9 12 15 12 15 22"></polyline></svg>',
    '用户管理': '<svg viewBox="0 0 24 24" width="18" height="18" stroke="currentColor" stroke-width="2" fill="none"><path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"></path><circle cx="9" cy="7" r="4"></circle><path d="M23 21v-2a4 4 0 0 0-3-3.87"></path><path d="M16 3.13a4 4 0 0 1 0 7.75"></path></svg>',
    '权限管理': '<svg viewBox="0 0 24 24" width="18" height="18" stroke="currentColor" stroke-width="2" fill="none"><circle cx="12" cy="12" r="3"></circle><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 0 1 0 2.83 2 2 0 0 1-2.83 0l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-2 2 2 2 0 0 1-2-2v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 0 1-2.83 0 2 2 0 0 1 0-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1-2-2 2 2 0 0 1 2-2h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 0 1 0-2.83 2 2 0 0 1 2.83 0l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 2-2 2 2 0 0 1 2 2v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 0 1 2.83 0 2 2 0 0 1 0 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 2 2 2 2 0 0 1-2 2h-.09a1.65 1.65 0 0 0-1.51 1z"></path></svg>',
    '商品管理': '<svg viewBox="0 0 24 24" width="18" height="18" stroke="currentColor" stroke-width="2" fill="none"><path d="M6 2L3 6v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2V6l-3-4z"></path><line x1="3" y1="6" x2="21" y2="6"></line><path d="M16 10a4 4 0 0 1-8 0"></path></svg>',
    '订单管理': '<svg viewBox="0 0 24 24" width="18" height="18" stroke="currentColor" stroke-width="2" fill="none"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path><polyline points="14 2 14 8 20 8"></polyline><line x1="16" y1="13" x2="8" y2="13"></line><line x1="16" y1="17" x2="8" y2="17"></line><polyline points="10 9 9 9 8 9"></polyline></svg>',
    '数据分析': '<svg viewBox="0 0 24 24" width="18" height="18" stroke="currentColor" stroke-width="2" fill="none"><polyline points="22 12 18 12 15 21 9 3 6 12 2 12"></polyline></svg>',
    '退单管理': '<svg viewBox="0 0 24 24" width="18" height="18" stroke="currentColor" stroke-width="2" fill="none"><polyline points="1 4 1 10 7 10"></polyline><path d="M3.51 15a9 9 0 1 0 2.13-9.36L1 10"></path></svg>',
    '库存管理': '<svg viewBox="0 0 24 24" width="18" height="18" stroke="currentColor" stroke-width="2" fill="none"><path d="M21 16V8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16z"></path><polyline points="3.27 6.96 12 12.01 20.73 6.96"></polyline><line x1="12" y1="22.08" x2="12" y2="12"></line></svg>',
    '客服管理': '<svg viewBox="0 0 24 24" width="18" height="18" stroke="currentColor" stroke-width="2" fill="none"><path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"></path></svg>',
    '团队成员': '<svg viewBox="0 0 24 24" width="16" height="16" stroke="currentColor" stroke-width="2" fill="none"><path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"></path><circle cx="9" cy="7" r="4"></circle><path d="M23 21v-2a4 4 0 0 0-3-3.87"></path><path d="M16 3.13a4 4 0 0 1 0 7.75"></path></svg>',
    '角色列表': '<svg viewBox="0 0 24 24" width="16" height="16" stroke="currentColor" stroke-width="2" fill="none"><path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"></path><circle cx="12" cy="7" r="4"></circle></svg>',
    '权限说明': '<svg viewBox="0 0 24 24" width="16" height="16" stroke="currentColor" stroke-width="2" fill="none"><rect x="3" y="11" width="18" height="11" rx="2" ry="2"></rect><path d="M7 11V7a5 5 0 0 1 10 0v4"></path></svg>',
    '商品列表': '<svg viewBox="0 0 24 24" width="16" height="16" stroke="currentColor" stroke-width="2" fill="none"><line x1="8" y1="6" x2="21" y2="6"></line><line x1="8" y1="12" x2="21" y2="12"></line><line x1="8" y1="18" x2="21" y2="18"></line><line x1="3" y1="6" x2="3.01" y2="6"></line><line x1="3" y1="12" x2="3.01" y2="12"></line><line x1="3" y1="18" x2="3.01" y2="18"></line></svg>',
    '分类列表': '<svg viewBox="0 0 24 24" width="16" height="16" stroke="currentColor" stroke-width="2" fill="none"><path d="M22 19a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h5l2 3h9a2 2 0 0 1 2 2z"></path></svg>',
    '订单列表': '<svg viewBox="0 0 24 24" width="16" height="16" stroke="currentColor" stroke-width="2" fill="none"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path><polyline points="14 2 14 8 20 8"></polyline></svg>',
    'default': '<svg viewBox="0 0 24 24" width="18" height="18" stroke="currentColor" stroke-width="2" fill="none"><circle cx="12" cy="12" r="10"></circle><line x1="12" y1="8" x2="12" y2="12"></line><line x1="12" y1="16" x2="12.01" y2="16"></line></svg>',
    'AI 智能助手': '<svg viewBox="0 0 24 24" width="18" height="18" stroke="currentColor" stroke-width="2" fill="none"><rect x="3" y="11" width="18" height="11" rx="2" ry="2"></rect><path d="M7 11V7a5 5 0 0 1 10 0v4"></path></svg>',
}

/**
 * 获取 SVG 图标
 * @param {string} menuName - 菜单名称
 * @returns {string} - SVG 图标 HTML
 */
const getSvgIcon = (menuName) => {
    return svgIcons[menuName] || svgIcons['default']
}

/**
 * 获取用户头像URL
 * @returns {string|null} - 头像URL或null
 */
const userAvatar = computed(() => {
    if (user.value?.avatar) {
        if (user.value.avatar.startsWith('http') || user.value.avatar.startsWith('data:')) {
            return user.value.avatar
        }
        return user.value.avatar
    }
    return null
})

/**
 * 生成头像占位符文字（取用户名首字符）
 * @returns {string} - 占位符文字
 */
const avatarPlaceholder = computed(() => {
    const username = user.value?.username || user.value?.nick_name || '用户'
    return username.charAt(0).toUpperCase()
})

/**
 * 判断菜单是否激活
 * @param {Object} menu - 菜单对象
 * @returns {boolean} - 是否激活
 */
const isMenuActive = (menu) => {
    if (menu.children && menu.children.length) {
        return menu.children.some(child => route.path === child.path)
    }
    return false
}

/**
 * 获取菜单列表
 */
const fetchMenus = async () => {
    try {
        const res = await getMenus('tree')
        if (res.data) {
            store.dispatch('setMenuList', res.data)
            expandMenuByCurrentPath()
        }
    } catch (error) {
        console.error('获取菜单失败:', error)
    }
}

/**
 * 根据当前路由路径展开对应菜单
 */
const expandMenuByCurrentPath = () => {
    store.dispatch('expandMenuByPath', route.path)
}

/**
 * 监听路由变化，自动展开对应菜单并刷新未读消息
 */
watch(() => route.path, (newPath) => {
    store.dispatch('expandMenuByPath', newPath)
    // 路由变化时刷新未读消息数量
    fetchUnreadCount()
})

/**
 * 监听页面可见性变化，页面激活时刷新未读消息
 */
const handleVisibilityChange = () => {
    if (document.visibilityState === 'visible') {
        fetchUnreadCount()
    }
}

/**
 * 监听来自消息中心页面的刷新事件
 */
const handleRefreshUnreadCount = () => {
    console.log('收到刷新未读消息事件')
    fetchUnreadCount()
}

onMounted(() => {
    store.dispatch('initAuth')
    fetchMenus()
    fetchUnreadCount()
    
    // 添加定时刷新，每 30 秒更新一次未读消息数量
    refreshTimer.value = setInterval(() => {
        fetchUnreadCount()
    }, 30000)
    
    // 监听页面可见性变化
    document.addEventListener('visibilitychange', handleVisibilityChange)
    
    // 监听自定义事件，用于消息中心页面通知刷新
    window.addEventListener('refreshUnreadCount', handleRefreshUnreadCount)
})

onUnmounted(() => {
    // 清理定时器
    if (refreshTimer.value) {
        clearInterval(refreshTimer.value)
        refreshTimer.value = null
    }
    // 移除事件监听
    document.removeEventListener('visibilitychange', handleVisibilityChange)
    window.removeEventListener('refreshUnreadCount', handleRefreshUnreadCount)
})

/**
 * 跳转到我的信息页面
 */
const goToMyInfo = () => {
    router.push('/menu/users/my_info')
}

/**
 * 处理用户登出
 */
const handleLogout = () => {
    localStorage.removeItem('token')
    localStorage.removeItem('level')
    localStorage.removeItem('user')
    sessionStorage.clear()
    store.dispatch('logout')
    router.push('/login')
}

/**
 * 切换菜单展开状态
 * @param {number} menuId - 菜单ID
 */
const toggleMenu = (menuId) => {
    store.dispatch('toggleMenu', menuId)
}

const closeRegisterTeamModal = () => {
    showRegisterTeamModal.value = false
    teamForm.name = ''
    teamForm.description = ''
    teamErrors.name = ''
}

const closeRegisterTeamSuccessModal = () => {
    showRegisterTeamSuccessModal.value = false
}

const validateTeamForm = () => {
    let isValid = true
    teamErrors.name = ''
    
    if (!teamForm.name.trim()) {
        teamErrors.name = '团队名称不能为空'
        isValid = false
    } else if (teamForm.name.length > 64) {
        teamErrors.name = '团队名称不能超过64个字符'
        isValid = false
    }
    
    return isValid
}

const handleRegisterTeam = async () => {
    if (!validateTeamForm()) {
        return
    }
    
    registerTeamLoading.value = true
    
    try {
        const response = await registerTeam({
            name: teamForm.name.trim(),
            description: teamForm.description.trim()
        })
        
        if (response.status === 200) {
            showRegisterTeamModal.value = false
            showRegisterTeamSuccessModal.value = true
            
            if (response.data && response.data.user) {
                store.dispatch('setUser', response.data.user)
                localStorage.setItem('user', JSON.stringify(response.data.user))
                localStorage.setItem('level', response.data.user.level)
            }
        }
    } catch (error) {
        console.error('注册团队失败:', error)
        teamErrors.name = error.message || '创建团队失败，请稍后重试'
    } finally {
        registerTeamLoading.value = false
    }
}

const closeApplyTeamModal = () => {
    showApplyTeamModal.value = false
    applyTeamForm.team_name = ''
    applyTeamForm.expected_level = 1
    applyTeamForm.message = ''
    applyTeamErrors.team_name = ''
    applyTeamErrors.expected_level = ''
}

const closeApplyTeamSuccessModal = () => {
    showApplyTeamSuccessModal.value = false
}

const validateApplyTeamForm = () => {
    let isValid = true
    applyTeamErrors.team_name = ''
    applyTeamErrors.expected_level = ''
    
    if (!applyTeamForm.team_name.trim()) {
        applyTeamErrors.team_name = '请输入团队名称'
        isValid = false
    }
    
    if (applyTeamForm.expected_level === undefined || applyTeamForm.expected_level === null) {
        applyTeamErrors.expected_level = '请选择期望权限等级'
        isValid = false
    } else if (applyTeamForm.expected_level < 0) {
        applyTeamErrors.expected_level = '权限等级不能为负数'
        isValid = false
    }
    
    return isValid
}

const handleApplyTeam = async () => {
    if (!validateApplyTeamForm()) {
        return
    }
    
    applyTeamLoading.value = true
    
    try {
        const response = await applyToTeam({
            team_name: applyTeamForm.team_name.trim(),
            expected_level: applyTeamForm.expected_level,
            message: applyTeamForm.message.trim()
        })
        
        if (response.status === 201) {
            showApplyTeamModal.value = false
            showApplyTeamSuccessModal.value = true
            fetchUnreadCount()
        }
    } catch (error) {
        console.error('申请加入团队失败:', error)
        applyTeamErrors.team_name = error.response?.data?.message || '申请失败，请稍后重试'
    } finally {
        applyTeamLoading.value = false
    }
}
</script>

<style scoped>
.layout-container {
    font-family: 'Microsoft YaHei', sans-serif;
    min-height: 100vh;
    display: flex;
    flex-direction: column;
    background-color: #f5f5f5;
}

.top-header {
    background-color: #fff;
    border-bottom: 1px solid #e0e0e0;
    padding: 10px 20px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
}

.header-left {
    display: flex;
    align-items: center;
    gap: 12px;
}

.header-left .system-logo {
    width: 36px;
    height: 36px;
    object-fit: contain;
}

.header-left .system-title {
    font-size: 18px;
    font-weight: 600;
    color: #333;
}

.header-right {
    display: flex;
    align-items: center;
    gap: 12px;
}

.header-right .user-avatar {
    width: 44px;
    height: 44px;
    border-radius: 50%;
    overflow: hidden;
    cursor: pointer;
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    border: 3px solid transparent;
    display: flex;
    align-items: center;
    justify-content: center;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    box-shadow: 0 2px 8px rgba(102, 126, 234, 0.2);
    position: relative;
}

.header-right .user-avatar::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    width: 100%;
    height: 100%;
    border-radius: 50%;
    background: linear-gradient(135deg, #764ba2 0%, #667eea 100%);
    opacity: 0;
    transition: opacity 0.3s ease;
}

.header-right .user-avatar:hover {
    transform: scale(1.1) rotate(5deg);
    border-color: #667eea;
    box-shadow: 0 6px 16px rgba(102, 126, 234, 0.4);
}

.header-right .user-avatar:hover::before {
    opacity: 1;
}

.header-right .user-avatar .avatar-img {
    width: 100%;
    height: 100%;
    object-fit: cover;
    position: relative;
    z-index: 1;
}

.header-right .user-avatar .avatar-placeholder {
    width: 100%;
    height: 100%;
    display: flex;
    align-items: center;
    justify-content: center;
    color: white;
    font-size: 16px;
    font-weight: 600;
    position: relative;
    z-index: 1;
}

.header-right .logout-btn {
    padding: 10px 20px;
    background: linear-gradient(135deg, #ff6b6b 0%, #ee5a5a 100%);
    color: white;
    border: none;
    border-radius: 8px;
    font-size: 14px;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    box-shadow: 0 4px 12px rgba(255, 107, 107, 0.3);
    position: relative;
    overflow: hidden;
}

.header-right .logout-btn::before {
    content: '';
    position: absolute;
    top: 0;
    left: -100%;
    width: 100%;
    height: 100%;
    background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.2), transparent);
    transition: left 0.5s ease;
}

.header-right .logout-btn:hover {
    background: linear-gradient(135deg, #ee5a5a 0%, #ff6b6b 100%);
    box-shadow: 0 6px 16px rgba(255, 107, 107, 0.4);
    transform: translateY(-2px);
}

.header-right .logout-btn:hover::before {
    left: 100%;
}

.header-right .logout-btn:active {
    transform: translateY(0);
    box-shadow: 0 2px 8px rgba(255, 107, 107, 0.3);
}

.header-right .register-team-btn {
    padding: 10px 20px;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    border: none;
    border-radius: 8px;
    font-size: 14px;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    box-shadow: 0 4px 12px rgba(102, 126, 234, 0.35);
    position: relative;
    overflow: hidden;
}

.header-right .register-team-btn::before {
    content: '';
    position: absolute;
    top: 0;
    left: -100%;
    width: 100%;
    height: 100%;
    background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.2), transparent);
    transition: left 0.5s ease;
}

.header-right .register-team-btn:hover {
    background: linear-gradient(135deg, #764ba2 0%, #667eea 100%);
    box-shadow: 0 6px 16px rgba(102, 126, 234, 0.45);
    transform: translateY(-2px);
}

.header-right .register-team-btn:hover::before {
    left: 100%;
}

.header-right .register-team-btn:active {
    transform: translateY(0);
    box-shadow: 0 2px 8px rgba(102, 126, 234, 0.3);
}

.header-right .join-team-btn {
    padding: 10px 20px;
    background: linear-gradient(135deg, #27ae60 0%, #219a52 100%);
    color: white;
    border: none;
    border-radius: 8px;
    font-size: 14px;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    box-shadow: 0 4px 12px rgba(39, 174, 96, 0.3);
    position: relative;
    overflow: hidden;
}

.header-right .join-team-btn::before {
    content: '';
    position: absolute;
    top: 0;
    left: -100%;
    width: 100%;
    height: 100%;
    background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.2), transparent);
    transition: left 0.5s ease;
}

.header-right .join-team-btn:hover {
    background: linear-gradient(135deg, #219a52 0%, #27ae60 100%);
    box-shadow: 0 6px 16px rgba(39, 174, 96, 0.4);
    transform: translateY(-2px);
}

.header-right .join-team-btn:hover::before {
    left: 100%;
}

.header-right .join-team-btn:active {
    transform: translateY(0);
    box-shadow: 0 2px 8px rgba(39, 174, 96, 0.3);
}

.header-right .message-center-btn {
    width: 44px;
    height: 44px;
    border-radius: 50%;
    background: linear-gradient(135deg, #f0f2f5 0%, #e4e7eb 100%);
    display: flex;
    align-items: center;
    justify-content: center;
    cursor: pointer;
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    position: relative;
    color: #666;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
}

.header-right .message-center-btn::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    width: 100%;
    height: 100%;
    border-radius: 50%;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    opacity: 0;
    transition: opacity 0.3s ease;
    z-index: 0;
}

.header-right .message-center-btn:hover {
    transform: scale(1.1);
    box-shadow: 0 6px 16px rgba(102, 126, 234, 0.3);
}

.header-right .message-center-btn:hover::before {
    opacity: 1;
}

.header-right .message-center-btn .message-badge {
    position: absolute;
    top: -2px;
    right: -2px;
    min-width: 20px;
    height: 20px;
    padding: 0 6px;
    background: linear-gradient(135deg, #ff6b6b 0%, #ee5a5a 100%);
    color: white;
    font-size: 11px;
    font-weight: 700;
    border-radius: 10px;
    display: flex;
    align-items: center;
    justify-content: center;
    box-shadow: 0 2px 6px rgba(255, 107, 107, 0.4);
    animation: badge-pulse 2s infinite;
    z-index: 10;
}

.header-right .message-center-btn .message-badge.badge-dot {
    min-width: 10px;
    height: 10px;
    padding: 0;
    border-radius: 50%;
    font-size: 0;
}

.header-right .message-center-btn .message-badge.badge-pulse {
    animation: badge-pulse 2s infinite;
}

@keyframes badge-pulse {
    0%, 100% { 
        transform: scale(1);
        box-shadow: 0 0 0 0 rgba(255, 107, 107, 0.7);
    }
    50% { 
        transform: scale(1.1);
        box-shadow: 0 0 0 6px rgba(255, 107, 107, 0);
    }
}

@keyframes badge-pop {
    0% { transform: scale(0); }
    50% { transform: scale(1.2); }
    100% { transform: scale(1); }
}

.header-right .message-center-btn .message-badge {
    animation: badge-pop 0.3s ease-out, badge-pulse 2s infinite 0.3s;
}

.header-right .message-center-btn {
    position: relative;
}

.main-container {
    display: flex;
    flex: 1;
    overflow: hidden;
}

.sidebar {
    width: 220px;
    background: linear-gradient(180deg, #1a1f36 0%, #252d4a 100%);
    color: #fff;
    display: flex;
    flex-direction: column;
    overflow-y: auto;
}

.sidebar::-webkit-scrollbar {
    width: 4px;
}

.sidebar::-webkit-scrollbar-track {
    background: transparent;
}

.sidebar::-webkit-scrollbar-thumb {
    background: rgba(255, 255, 255, 0.2);
    border-radius: 2px;
}

.sidebar-nav {
    flex: 1;
    padding: 0 0 20px 0;
}

.sidebar-header {
    padding: 20px 20px 15px;
    border-bottom: 1px solid rgba(255, 255, 255, 0.08);
    margin-bottom: 10px;
}

.sidebar-title {
    font-size: 12px;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 1px;
    color: rgba(255, 255, 255, 0.5);
}

.nav-menu {
    list-style: none;
    padding: 0;
    margin: 0;
}

.nav-item {
    margin: 2px 8px;
}

.nav-link {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 12px 16px;
    color: rgba(255, 255, 255, 0.7);
    text-decoration: none;
    transition: all 0.2s ease;
    border-radius: 8px;
    cursor: pointer;
}

.nav-link:hover {
    background-color: rgba(255, 255, 255, 0.08);
    color: #fff;
}

.nav-link.router-link-active,
.nav-item.active > .nav-link {
    background: linear-gradient(90deg, rgba(52, 152, 219, 0.3) 0%, rgba(52, 152, 219, 0.1) 100%);
    color: #fff;
}

.nav-item.active > .nav-link {
    border-left: 3px solid #3498db;
    padding-left: 13px;
}

.nav-content {
    display: flex;
    align-items: center;
    flex: 1;
    min-width: 0;
}

.nav-icon {
    display: flex;
    align-items: center;
    justify-content: center;
    width: 24px;
    min-width: 24px;
    height: 24px;
    color: inherit;
}

.nav-icon :deep(svg) {
    stroke: currentColor;
}

.nav-text {
    font-size: 14px;
    font-weight: 500;
    margin-left: 12px;
    flex: 1;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}

.submenu-arrow {
    display: flex;
    align-items: center;
    justify-content: center;
    width: 20px;
    height: 20px;
    color: rgba(255, 255, 255, 0.5);
    transition: transform 0.3s ease;
}

.submenu-arrow.expanded {
    transform: rotate(180deg);
}

.nav-submenu {
    list-style: none;
    padding: 4px 0 4px 20px;
    margin: 0;
    background-color: rgba(0, 0, 0, 0.15);
    border-radius: 0 0 8px 8px;
}

.nav-subitem {
    margin: 2px 0;
}

.nav-subitem.active .nav-sublink {
    background-color: rgba(52, 152, 219, 0.3);
    color: #fff;
}

.nav-sublink {
    display: flex;
    align-items: center;
    padding: 10px 16px;
    color: rgba(255, 255, 255, 0.6);
    text-decoration: none;
    transition: all 0.2s ease;
    border-radius: 6px;
    font-size: 13px;
}

.nav-sublink:hover {
    background-color: rgba(255, 255, 255, 0.08);
    color: #fff;
}

.nav-sublink .nav-icon {
    width: 20px;
    min-width: 20px;
    height: 20px;
}

.nav-sublink .nav-text {
    font-size: 13px;
    margin-left: 10px;
}

.submenu-enter-active,
.submenu-leave-active {
    transition: all 0.3s ease;
    overflow: hidden;
}

.submenu-enter-from,
.submenu-leave-to {
    opacity: 0;
    max-height: 0;
    padding-top: 0;
    padding-bottom: 0;
}

.submenu-enter-to,
.submenu-leave-from {
    opacity: 1;
    max-height: 500px;
}

.main-content {
    flex: 1;
    display: flex;
    flex-direction: column;
    background-color: #f9f9f9;
    overflow-y: auto;
}

.modal-overlay {
    position: fixed;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background-color: rgba(0, 0, 0, 0.55);
    backdrop-filter: blur(4px);
    display: flex;
    align-items: center;
    justify-content: center;
    z-index: 2000;
    animation: fadeIn 0.3s cubic-bezier(0.4, 0, 0.2, 1);
}

.modal-content {
    background-color: white;
    border-radius: 16px;
    box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3), 0 0 0 1px rgba(255, 255, 255, 0.1);
    width: 400px;
    max-width: 90%;
    animation: slideIn 0.3s cubic-bezier(0.34, 1.56, 0.64, 1);
    overflow: hidden;
}

.modal-header {
    padding: 24px 24px 20px;
    border-bottom: 1px solid #f0f0f0;
    display: flex;
    justify-content: space-between;
    align-items: center;
    background: linear-gradient(135deg, #f8f9fa 0%, #ffffff 100%);
}

.modal-header h3 {
    margin: 0;
    color: #333;
    font-size: 18px;
    font-weight: 700;
    letter-spacing: -0.02em;
}

.close-btn {
    background: linear-gradient(135deg, #f0f0f0 0%, #e0e0e0 100%);
    border: none;
    font-size: 24px;
    cursor: pointer;
    color: #666;
    padding: 0;
    width: 32px;
    height: 32px;
    display: flex;
    align-items: center;
    justify-content: center;
    border-radius: 50%;
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    box-shadow: 0 2px 6px rgba(0, 0, 0, 0.1);
    position: relative;
    overflow: hidden;
}

.close-btn::before {
    content: '';
    position: absolute;
    top: 0;
    left: -100%;
    width: 100%;
    height: 100%;
    background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.3), transparent);
    transition: left 0.5s ease;
}

.close-btn:hover {
    background: linear-gradient(135deg, #ff6b6b 0%, #ee5a5a 100%);
    color: white;
    box-shadow: 0 4px 12px rgba(255, 107, 107, 0.3);
    transform: rotate(90deg) scale(1.1);
}

.close-btn:hover::before {
    left: 100%;
}

.close-btn:active {
    transform: rotate(90deg) scale(1);
    box-shadow: 0 2px 6px rgba(255, 107, 107, 0.3);
}

.modal-body {
    padding: 30px 24px;
    text-align: center;
    background: linear-gradient(180deg, #ffffff 0%, #fafbfc 100%);
}

.modal-footer {
    padding: 20px 24px 24px;
    border-top: 1px solid #f0f0f0;
    display: flex;
    justify-content: center;
    gap: 12px;
    background: linear-gradient(135deg, #fafbfc 0%, #f8f9fa 100%);
}

.confirm-btn {
    padding: 12px 32px;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    border: none;
    border-radius: 12px;
    font-size: 15px;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    box-shadow: 0 4px 14px rgba(102, 126, 234, 0.35);
    position: relative;
    overflow: hidden;
}

.confirm-btn::before {
    content: '';
    position: absolute;
    top: 0;
    left: -100%;
    width: 100%;
    height: 100%;
    background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.2), transparent);
    transition: left 0.5s ease;
}

.confirm-btn:hover:not(:disabled) {
    background: linear-gradient(135deg, #764ba2 0%, #667eea 100%);
    box-shadow: 0 6px 20px rgba(102, 126, 234, 0.45);
    transform: translateY(-2px);
}

.confirm-btn:hover:not(:disabled)::before {
    left: 100%;
}

.confirm-btn:active:not(:disabled) {
    transform: translateY(0);
    box-shadow: 0 2px 8px rgba(102, 126, 234, 0.3);
}

.confirm-btn:disabled {
    opacity: 0.6;
    cursor: not-allowed;
    transform: none;
    box-shadow: none;
}

.cancel-btn {
    padding: 12px 32px;
    background: linear-gradient(135deg, #ffffff 0%, #f8f9fa 100%);
    border: 2px solid #e0e0e0;
    border-radius: 12px;
    font-size: 15px;
    font-weight: 600;
    color: #666;
    cursor: pointer;
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    box-shadow: 0 2px 6px rgba(0, 0, 0, 0.08);
    position: relative;
    overflow: hidden;
}

.cancel-btn::before {
    content: '';
    position: absolute;
    top: 0;
    left: -100%;
    width: 100%;
    height: 100%;
    background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.2), transparent);
    transition: left 0.5s ease;
}

.cancel-btn:hover {
    background: linear-gradient(135deg, #f8f9fa 0%, #e8e8e8 100%);
    border-color: #d0d0d0;
    color: #333;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.12);
    transform: translateY(-2px);
}

.cancel-btn:hover::before {
    left: 100%;
}

.cancel-btn:active {
    transform: translateY(0);
    box-shadow: 0 2px 6px rgba(0, 0, 0, 0.08);
}

.register-team-modal {
    width: 450px;
}

.register-team-icon {
    display: flex;
    justify-content: center;
    margin-bottom: 15px;
    color: #667eea;
}

.register-team-desc {
    text-align: center;
    color: #666;
    font-size: 14px;
    margin-bottom: 20px;
}

.join-team-modal {
    width: 450px;
}

.apply-team-modal {
    width: 550px;
    max-height: 90vh;
    overflow-y: auto;
}

.apply-team-icon {
    display: flex;
    justify-content: center;
    margin-bottom: 15px;
    color: #52c41a;
}

.apply-team-desc {
    text-align: center;
    color: #666;
    font-size: 14px;
    margin-bottom: 20px;
}

.loading-teams,
.no-teams {
    text-align: center;
    padding: 20px;
    color: #999;
    background-color: #f9f9f9;
    border-radius: 8px;
}

.team-select-list {
    max-height: 200px;
    overflow-y: auto;
    border: 1px solid #e8e8e8;
    border-radius: 8px;
}

.team-select-item {
    display: flex;
    align-items: center;
    padding: 12px;
    cursor: pointer;
    transition: all 0.2s ease;
    border-bottom: 1px solid #f0f0f0;
}

.team-select-item:last-child {
    border-bottom: none;
}

.team-select-item:hover {
    background-color: #f5f7ff;
}

.team-select-item.selected {
    background-color: #e6f7ff;
    border-left: 3px solid #667eea;
}

.team-select-icon {
    width: 40px;
    height: 40px;
    display: flex;
    align-items: center;
    justify-content: center;
    background: linear-gradient(135deg, #f0f2f5 0%, #e4e7eb 100%);
    border-radius: 8px;
    margin-right: 12px;
    color: #667eea;
}

.team-select-item.selected .team-select-icon {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
}

.team-select-info {
    flex: 1;
}

.team-select-name {
    font-size: 14px;
    font-weight: 600;
    color: #333;
    margin-bottom: 2px;
}

.team-select-desc {
    font-size: 12px;
    color: #999;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
}

.team-select-check {
    width: 24px;
    height: 24px;
    display: flex;
    align-items: center;
    justify-content: center;
}

.level-options {
    display: flex;
    flex-direction: column;
    gap: 10px;
}

.level-option {
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 12px 16px;
    border: 2px solid #e8e8e8;
    border-radius: 8px;
    cursor: pointer;
    transition: all 0.2s ease;
}

.level-option:hover {
    border-color: #667eea;
    background-color: #f9f9ff;
}

.level-option.selected {
    border-color: #667eea;
    background-color: #f0f0ff;
}

.level-radio {
    width: 18px;
    height: 18px;
    border: 2px solid #d9d9d9;
    border-radius: 50%;
    position: relative;
    transition: all 0.2s ease;
}

.level-option.selected .level-radio {
    border-color: #667eea;
}

.level-option.selected .level-radio::after {
    content: '';
    position: absolute;
    top: 50%;
    left: 50%;
    transform: translate(-50%, -50%);
    width: 8px;
    height: 8px;
    background-color: #667eea;
    border-radius: 50%;
}

.level-text {
    font-size: 14px;
    color: #333;
}

.custom-level-input {
    margin-top: 10px;
}

.form-item {
    margin-bottom: 16px;
    text-align: left;
}

.form-label {
    display: block;
    font-size: 14px;
    font-weight: 500;
    color: #333;
    margin-bottom: 8px;
}

.form-label .required {
    color: #ff6b6b;
}

.form-input {
    width: 100%;
    padding: 10px 12px;
    border: 1px solid #ddd;
    border-radius: 6px;
    font-size: 14px;
    transition: border-color 0.3s ease;
    box-sizing: border-box;
}

.form-input:focus {
    outline: none;
    border-color: #667eea;
    box-shadow: 0 0 0 2px rgba(102, 126, 234, 0.1);
}

.form-textarea {
    width: 100%;
    padding: 10px 12px;
    border: 1px solid #ddd;
    border-radius: 6px;
    font-size: 14px;
    transition: border-color 0.3s ease;
    resize: vertical;
    min-height: 80px;
    box-sizing: border-box;
    font-family: inherit;
}

.form-textarea:focus {
    outline: none;
    border-color: #667eea;
    box-shadow: 0 0 0 2px rgba(102, 126, 234, 0.1);
}

.error-text {
    color: #ff6b6b;
    font-size: 12px;
    margin-top: 4px;
}

.success-icon {
    display: flex;
    justify-content: center;
    margin-bottom: 20px;
    animation: bounce 0.5s ease;
}

.success-message {
    font-size: 16px;
    color: #333;
    margin: 0;
    line-height: 1.5;
    text-align: center;
}

@keyframes fadeIn {
    from { 
        opacity: 0;
        backdrop-filter: blur(0px);
    }
    to { 
        opacity: 1;
        backdrop-filter: blur(4px);
    }
}

@keyframes slideIn {
    from {
        transform: translateY(-30px) scale(0.95);
        opacity: 0;
    }
    to {
        transform: translateY(0) scale(1);
        opacity: 1;
    }
}

@keyframes bounce {
    0%, 20%, 50%, 80%, 100% { transform: translateY(0); }
    40% { transform: translateY(-20px); }
    60% { transform: translateY(-10px); }
}

@keyframes pulse {
    0% { transform: scale(1) translateY(0); opacity: 1; }
    25% { transform: scale(1.1) translateY(-10px); opacity: 0.9; }
    50% { transform: scale(1) translateY(0); opacity: 1; }
    75% { transform: scale(1.1) translateY(-10px); opacity: 0.9; }
    100% { transform: scale(1) translateY(0); opacity: 1; }
}

.pulse-animation {
    animation: pulse 3s infinite ease-in-out;
}

@media (max-width: 768px) {
    .sidebar {
        width: 180px;
    }
    
    .nav-link {
        padding: 10px 12px;
    }
    
    .nav-text {
        font-size: 13px;
    }
}
</style>
