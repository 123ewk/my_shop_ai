<template>
    <div class="user-list-content">
        <div class="content-body">
            <div class="page-header">
                <h3>团队成员</h3>
                <div class="header-actions">
                    <button class="btn-danger leave-btn" @click="handleLeaveTeam" v-if="currentUser && currentUser.team_id">
                        <span>🚪 退出团队</span>
                    </button>
                    <button class="btn-primary invite-btn" @click="showInviteModalFunc" v-if="canWrite">
                        <span class="btn-icon">
                            <svg viewBox="0 0 24 24" width="16" height="16" stroke="currentColor" stroke-width="3" fill="none">
                                <line x1="12" y1="5" x2="12" y2="19"></line>
                                <line x1="5" y1="12" x2="19" y2="12"></line>
                            </svg>
                        </span>
                        <span>拉入团队</span>
                    </button>
                    <button class="btn-success add-btn" @click="handleAddUser" v-if="canWrite">
                        <span class="btn-icon">
                            <svg viewBox="0 0 24 24" width="16" height="16" stroke="currentColor" stroke-width="3" fill="none">
                                <line x1="12" y1="5" x2="12" y2="19"></line>
                                <line x1="5" y1="12" x2="19" y2="12"></line>
                            </svg>
                        </span>
                        <span>创建成员账号</span>
                    </button>
                    <div class="search-box">
                        <input 
                            type="text" 
                            v-model="searchKeyword" 
                            placeholder="搜索用户名/手机号" 
                            class="search-input"
                        >
                        <button v-if="searchKeyword" class="clear-btn" @click="clearSearch">✕</button>
                        <button class="search-btn" @click="handleSearch">搜索</button>
                    </div>
                </div>
            </div>

            <div class="table-container">
                <table class="user-table">
                    <thead>
                        <tr>
                            <th>成员用户名</th>
                            <th>昵称</th>
                            <th>手机号</th>
                            <th>邮箱</th>
                            <th>创建时间</th>
                            <th>操作</th>
                        </tr>
                    </thead>
                    <tbody v-if="userList.length > 0">
                        <tr v-for="user in userList" :key="user.id">
                            <td>{{ user.username }}</td>
                            <td>{{ user.nick_name || '-' }}</td>
                            <td>{{ maskPhone(user.phone) }}</td>
                            <td>{{ user.email || '-' }}</td>
                            <td>{{ formatDate(user.create_time) }}</td>
                            <td>
                                <button class="action-btn edit-btn" @click="handleEdit(user)" v-if="canWrite">
                                    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                                        <path d="M11 4H4a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7"/>
                                        <path d="M18.5 2.5a2.121 2.121 0 0 1 3 3L12 15l-4 1 1-4 9.5-9.5z"/>
                                    </svg>
                                    编辑
                                </button>
                                <button class="action-btn delete-btn" @click="handleDelete(user)" v-if="canWrite">
                                    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                                        <polyline points="3 6 5 6 21 6"/>
                                        <path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"/>
                                        <line x1="10" y1="11" x2="10" y2="17"/>
                                        <line x1="14" y1="11" x2="14" y2="17"/>
                                    </svg>
                                    删除
                                </button>
                                <button class="action-btn kick-btn" @click="handleKick(user)" v-if="isAdmin && user.id !== currentUser?.id">
                                    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                                        <path d="M16 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/>
                                        <circle cx="8.5" cy="7" r="4"/>
                                        <line x1="18" y1="8" x2="23" y2="13"/>
                                        <line x1="23" y1="8" x2="18" y2="13"/>
                                    </svg>
                                    踢出
                                </button>
                                <span v-if="!canWrite" class="readonly-tip">只读</span>
                            </td>
                        </tr>
                    </tbody>
                    <tbody v-else>
                        <tr>
                            <td colspan="6" class="empty-data">
                                <div v-if="loading" class="loading-text">加载中...</div>
                                <div v-else class="no-data">暂无数据</div>
                            </td>
                        </tr>
                    </tbody>
                </table>
            </div>

            <div class="pagination" v-if="total > 0">
                <div class="pagination-info">
                    共 {{ total }} 条记录，第 {{ currentPage }} / {{ totalPages }} 页
                </div>
                <div class="pagination-btns">
                    <button 
                        class="page-btn" 
                        :disabled="currentPage <= 1" 
                        @click="changePage(1)"
                    >首页</button>
                    <button 
                        class="page-btn" 
                        :disabled="currentPage <= 1" 
                        @click="changePage(currentPage - 1)"
                    >上一页</button>
                    <button 
                        class="page-btn" 
                        :disabled="currentPage >= totalPages" 
                        @click="changePage(currentPage + 1)"
                    >下一页</button>
                    <button 
                        class="page-btn" 
                        :disabled="currentPage >= totalPages" 
                        @click="changePage(totalPages)"
                    >末页</button>
                </div>
            </div>
        </div>

        <div v-if="showEditModal" class="modal-overlay" @click.self="closeEditModal">
            <div class="modal-content">
                <div class="modal-header">
                    <h3>编辑用户</h3>
                    <button class="modal-close" @click="closeEditModal">&times;</button>
                </div>
                <div class="modal-body">
                    <div class="form-group">
                        <label>昵称 <span class="field-hint">(2-20个字符)</span></label>
                        <input 
                            type="text" 
                            v-model="editForm.nick_name" 
                            placeholder="请输入昵称"
                            class="form-input"
                            :class="{ 'input-error': formErrors.nick_name }"
                            @input="validateField('nick_name')"
                            @blur="validateField('nick_name')"
                        >
                        <span v-if="formErrors.nick_name" class="error-message">{{ formErrors.nick_name }}</span>
                    </div>
                    <div class="form-group">
                        <label>手机号 <span class="field-hint">(11位手机号)</span></label>
                        <input 
                            type="text" 
                            v-model="editForm.phone" 
                            placeholder="请输入手机号"
                            class="form-input"
                            :class="{ 'input-error': formErrors.phone }"
                            @input="validateField('phone')"
                            @blur="validateField('phone')"
                        >
                        <span v-if="formErrors.phone" class="error-message">{{ formErrors.phone }}</span>
                    </div>
                    <div class="form-group">
                        <label>邮箱 <span class="field-hint">(正确邮箱格式)</span></label>
                        <input 
                            type="email" 
                            v-model="editForm.email" 
                            placeholder="请输入邮箱"
                            class="form-input"
                            :class="{ 'input-error': formErrors.email }"
                            @input="validateField('email')"
                            @blur="validateField('email')"
                        >
                        <span v-if="formErrors.email" class="error-message">{{ formErrors.email }}</span>
                    </div>
                    <div class="form-group">
                        <label>权限等级</label>
                        <select 
                            v-model="editForm.level" 
                            class="form-input form-select"
                            :disabled="editForm.id === currentUser?.id"
                        >
                            <option :value="0">超级管理员</option>
                            <option :value="1">只读用户</option>
                            <option :value="2">无权限用户</option>
                        </select>
                        <span v-if="editForm.id === currentUser?.id" class="field-hint">不能修改自己的权限</span>
                        <span v-if="editForm.level === 0 && adminCount >= 3 && editForm.originalLevel !== 0" class="error-message warning-text">
                            当前团队已有{{ adminCount }}个超级管理员，已达上限
                        </span>
                    </div>
                </div>
                <div class="modal-footer">
                    <button class="btn-cancel" @click="closeEditModal">取消</button>
                    <button class="btn-save" @click="saveEdit" :disabled="editLoading">
                        {{ editLoading ? '保存中...' : '保存' }}
                    </button>
                </div>
            </div>
        </div>

        <div v-if="showAddModal" class="modal-overlay" @click.self="closeAddModal">
            <div class="modal-content add-modal">
                <div class="modal-header">
                    <h3>创建成员账号</h3>
                    <button class="modal-close" @click="closeAddModal">&times;</button>
                </div>
                <div class="modal-body">
                    <div class="form-group">
                        <label>用户名 <span class="required">*</span></label>
                        <input 
                            type="text" 
                            v-model="addForm.username" 
                            placeholder="请输入用户名(3-20个字符)"
                            class="form-input"
                            :class="{ 'input-error': addFormErrors.username }"
                            @input="validateAddField('username')"
                            @blur="validateAddField('username')"
                        >
                        <span v-if="addFormErrors.username" class="error-message">{{ addFormErrors.username }}</span>
                    </div>
                    <div class="form-row">
                        <div class="form-group half">
                            <label>密码 <span class="required">*</span></label>
                            <input 
                                type="password" 
                                v-model="addForm.password" 
                                placeholder="请输入密码(至少6位)"
                                class="form-input"
                                :class="{ 'input-error': addFormErrors.password }"
                                @input="validateAddField('password')"
                                @blur="validateAddField('password')"
                            >
                            <span v-if="addFormErrors.password" class="error-message">{{ addFormErrors.password }}</span>
                        </div>
                        <div class="form-group half">
                            <label>确认密码 <span class="required">*</span></label>
                            <input 
                                type="password" 
                                v-model="addForm.confirm_password" 
                                placeholder="请再次输入密码"
                                class="form-input"
                                :class="{ 'input-error': addFormErrors.confirm_password }"
                            >
                            <span v-if="addFormErrors.confirm_password" class="error-message">{{ addFormErrors.confirm_password }}</span>
                        </div>
                    </div>
                    <div class="form-group">
                        <label>昵称</label>
                        <input 
                            type="text" 
                            v-model="addForm.nick_name" 
                            placeholder="请输入昵称(2-20个字符)"
                            class="form-input"
                            :class="{ 'input-error': addFormErrors.nick_name }"
                            @input="validateAddField('nick_name')"
                            @blur="validateAddField('nick_name')"
                        >
                        <span v-if="addFormErrors.nick_name" class="error-message">{{ addFormErrors.nick_name }}</span>
                    </div>
                    <div class="form-row">
                        <div class="form-group half">
                            <label>手机号 <span class="required">*</span></label>
                            <input 
                                type="text" 
                                v-model="addForm.phone" 
                                placeholder="请输入手机号"
                                class="form-input"
                                :class="{ 'input-error': addFormErrors.phone }"
                                @input="validateAddField('phone')"
                                @blur="validateAddField('phone')"
                            >
                            <span v-if="addFormErrors.phone" class="error-message">{{ addFormErrors.phone }}</span>
                        </div>
                        <div class="form-group half">
                            <label>邮箱 <span class="required">*</span></label>
                            <input 
                                type="email" 
                                v-model="addForm.email" 
                                placeholder="请输入邮箱"
                                class="form-input"
                                :class="{ 'input-error': addFormErrors.email }"
                                @input="validateAddField('email')"
                                @blur="validateAddField('email')"
                            >
                            <span v-if="addFormErrors.email" class="error-message">{{ addFormErrors.email }}</span>
                        </div>
                    </div>
                    <div class="form-row">
                        <div class="form-group half">
                            <label>所属团队</label>
                            <div class="form-input readonly-field">
                                {{ currentTeamName || '无团队' }}
                            </div>
                            <input type="hidden" v-model="addForm.team_id" />
                        </div>
                        <div class="form-group half">
                            <label>权限等级</label>
                            <select 
                                v-model="addForm.level" 
                                class="form-input form-select"
                            >
                                <option :value="0">超级管理员</option>
                                <option :value="1">只读用户</option>
                                <option :value="2">无权限用户</option>
                            </select>
                            <span v-if="addForm.level === 0 && adminCount >= 3" class="error-message warning-text">
                                当前团队已有{{ adminCount }}个超级管理员，已达上限
                            </span>
                        </div>
                    </div>
                </div>
                <div class="modal-footer">
                    <button class="btn-cancel" @click="closeAddModal">取消</button>
                    <button class="btn-save" @click="saveAddUser" :disabled="addLoading">
                        {{ addLoading ? '添加中...' : '添加' }}
                    </button>
                </div>
            </div>
        </div>

        <div v-if="showInviteModal" class="modal-overlay" @click.self="closeInviteModal">
            <div class="modal-content invite-modal">
                <div class="modal-header">
                    <h3>拉入团队</h3>
                    <button class="modal-close" @click="closeInviteModal">&times;</button>
                </div>
                <div class="modal-body">
                    <div class="form-group">
                        <label>用户名 <span class="required">*</span></label>
                        <input 
                            type="text" 
                            v-model="inviteForm.username" 
                            placeholder="请输入要拉入的用户名"
                            class="form-input"
                        >
                        <span class="field-hint">输入已存在但未加入当前团队的用户名</span>
                    </div>
                    <div class="form-group">
                        <label>权限等级 <span class="required">*</span></label>
                        <select v-model="inviteForm.level" class="form-input">
                            <option :value="0">超级管理员</option>
                            <option :value="1">只读用户</option>
                            <option :value="2">无权限用户</option>
                        </select>
                        <span v-if="inviteForm.level === 0 && adminCount >= 3" class="error-message warning-text">
                            当前团队已有{{ adminCount }}个超级管理员，已达上限
                        </span>
                    </div>
                </div>
                <div class="modal-footer">
                    <button class="btn-cancel" @click="closeInviteModal">取消</button>
                    <button class="btn-save" @click="confirmInvite" :disabled="inviteLoading || !inviteForm.username">
                        {{ inviteLoading ? '拉入中...' : '确认拉入' }}
                    </button>
                </div>
            </div>
        </div>

        <Transition name="toast">
            <div v-if="showToast" class="custom-toast" :class="toastType">
                <div class="toast-icon">
                    <div v-if="toastType === 'success'" class="success-icon">
                        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3">
                            <path class="check-path" d="M5 13l4 4L19 7" />
                        </svg>
                    </div>
                    <div v-else-if="toastType === 'error'" class="error-icon">
                        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3">
                            <path class="cross-path-left" d="M6 6l12 12" />
                            <path class="cross-path-right" d="M18 6L6 18" />
                        </svg>
                    </div>
                    <div v-else-if="toastType === 'warning'" class="warning-icon">
                        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3">
                            <path class="warn-path" d="M12 9v4m0 4h.01" stroke-linecap="round" />
                        </svg>
                    </div>
                </div>
                <div class="toast-content">
                    <div class="toast-title">{{ toastTitle }}</div>
                    <div class="toast-message">{{ toastMessage }}</div>
                </div>
                <button class="toast-close" @click="hideToast">✕</button>
                <div class="toast-progress">
                    <div class="progress-bar" :style="{ animationDuration: toastDuration + 'ms' }" :key="toastKey"></div>
                </div>
            </div>
        </Transition>

        <Transition name="confirm">
            <div v-if="showConfirm" class="confirm-overlay" @click.self="cancelConfirm">
                <div class="confirm-modal">
                    <div class="confirm-icon-wrapper" :class="confirmType">
                        <div v-if="confirmType === 'danger'" class="confirm-icon danger">
                            <svg viewBox="0 0 24 24" fill="none">
                                <circle cx="12" cy="12" r="10" stroke="currentColor" stroke-width="2" fill="none"/>
                                <path d="M12 8v4m0 4h.01" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
                            </svg>
                        </div>
                        <div v-else class="confirm-icon info">
                            <svg viewBox="0 0 24 24" fill="none">
                                <circle cx="12" cy="12" r="10" stroke="currentColor" stroke-width="2" fill="none"/>
                                <path d="M12 16v-4m0-4h.01" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
                            </svg>
                        </div>
                    </div>
                    <h3 class="confirm-title">{{ confirmTitle }}</h3>
                    <p class="confirm-message">{{ confirmMessage }}</p>
                    <div class="confirm-buttons">
                        <button class="confirm-btn cancel" @click="cancelConfirm">
                            <span>取消</span>
                        </button>
                        <button class="confirm-btn confirm" :class="confirmType" @click="confirmAction">
                            <span>{{ confirmBtnText }}</span>
                        </button>
                    </div>
                </div>
            </div>
        </Transition>
    </div>
</template>

<script setup>
import { ref, onMounted, computed, watch } from 'vue'
import { useStore } from 'vuex'
import { useRouter } from 'vue-router'
import { getUserList, updateUser, deleteUser, addUser, searchUserByUsername, inviteToTeam, leaveTeam, kickFromTeam } from '../api/index'

const store = useStore()
const router = useRouter()

const canWrite = computed(() => store.getters.canWrite)
const currentUser = computed(() => store.getters.user)
const isAdmin = computed(() => currentUser.value?.level === 0)
const currentTeamId = computed(() => currentUser.value?.team_id || null)
const currentTeamName = computed(() => currentUser.value?.team_name || '未分配团队')
const userList = ref([])
const loading = ref(false)
const searchKeyword = ref('')
const currentPage = ref(1)
const pageSize = ref(10)
const total = ref(0)
let searchTimer = null

const showEditModal = ref(false)
const editForm = ref({
    id: null,
    nick_name: '',
    phone: '',
    email: '',
    level: 1,
    originalLevel: null
})
const editLoading = ref(false)
const deleteLoading = ref(false)

const showAddModal = ref(false)
const addForm = ref({
    username: '',
    password: '',
    confirm_password: '',
    nick_name: '',
    phone: '',
    email: '',
    team_id: null,
    level: 1
})
const addLoading = ref(false)
const teamList = ref([])

const showInviteModal = ref(false)
const inviteForm = ref({
    username: '',
    level: 1
})
const inviteLoading = ref(false)

const addFormErrors = ref({
    username: '',
    password: '',
    confirm_password: '',
    nick_name: '',
    phone: '',
    email: ''
})

/**
 * 表单验证规则（与注册页面保持一致）
 */
const formRules = {
    nick_name: {
        minLength: 2,
        maxLength: 20,
        messages: {
            minLength: '昵称至少2个字符',
            maxLength: '昵称最多20个字符'
        }
    },
    phone: {
        pattern: /^1[3-9]\d{9}$/,
        messages: {
            pattern: '请输入正确的手机号'
        }
    },
    email: {
        pattern: /^[^\s@]+@[^\s@]+\.[^\s@]+$/,
        messages: {
            pattern: '请输入正确的邮箱格式'
        }
    },
    username: {
        minLength: 3,
        maxLength: 20,
        pattern: /^[a-zA-Z0-9_\u4e00-\u9fa5]+$/,
        messages: {
            minLength: '用户名至少3个字符',
            maxLength: '用户名最多20个字符',
            pattern: '用户名只能包含字母、数字、下划线和中文'
        }
    },
    password: {
        minLength: 6,
        messages: {
            minLength: '密码至少6个字符'
        }
    }
}

const formErrors = ref({
    nick_name: '',
    phone: '',
    email: ''
})

const showToast = ref(false)
const toastType = ref('success')
const toastTitle = ref('')
const toastMessage = ref('')
const toastDuration = ref(3000)
const toastKey = ref(0)
let toastTimer = null

const showConfirm = ref(false)
const confirmType = ref('danger')
const confirmTitle = ref('')
const confirmMessage = ref('')
const confirmBtnText = ref('确定')
let confirmCallback = null
let pendingDeleteUser = null

const totalPages = computed(() => Math.ceil(total.value / pageSize.value) || 1)

/**
 * 计算当前团队超级管理员数量
 * @returns {number} - 超级管理员数量
 */
const adminCount = computed(() => {
    return userList.value.filter(user => user.level === 0).length
})

/**
 * 按用户名ASCII码排序，超级管理员(level=0)排在第一位
 * @param {Array} list - 用户列表
 * @returns {Array} 排序后的用户列表
 */
const sortUserList = (list) => {
    if (!list || list.length === 0) return []
    
    return [...list].sort((a, b) => {
        if (a.level === 0 && b.level !== 0) return -1
        if (a.level !== 0 && b.level === 0) return 1
        const usernameA = a.username || ''
        const usernameB = b.username || ''
        return usernameA.localeCompare(usernameB, 'en')
    })
}

const fetchUserList = async () => {
    loading.value = true
    try {
        const res = await getUserList({
            pnum: currentPage.value,
            psize: pageSize.value,
            keyword: searchKeyword.value
        })
        if (res.data && res.data.list) {
            userList.value = sortUserList(res.data.list)
            total.value = res.data.total || 0
        } else if (res.data) {
            const rawList = res.data.list || res.data.user_list || res.data || []
            userList.value = sortUserList(rawList)
            total.value = res.data.total || userList.value.length
        }
    } catch (error) {
        console.error('获取用户列表失败:', error)
        userList.value = []
    } finally {
        loading.value = false
    }
}

const handleSearch = () => {
    currentPage.value = 1
    fetchUserList()
}

const clearSearch = () => {
    searchKeyword.value = ''
    currentPage.value = 1
    fetchUserList()
}

watch(searchKeyword, (newVal) => {
    if (searchTimer) {
        clearTimeout(searchTimer)
    }
    searchTimer = setTimeout(() => {
        currentPage.value = 1
        fetchUserList()
    }, 300)
})

const changePage = (page) => {
    currentPage.value = page
    fetchUserList()
}

const formatDate = (dateStr) => {
    if (!dateStr) return '-'
    const date = new Date(dateStr)
    const year = date.getFullYear()
    const month = String(date.getMonth() + 1).padStart(2, '0')
    const day = String(date.getDate()).padStart(2, '0')
    const hours = String(date.getHours()).padStart(2, '0')
    const minutes = String(date.getMinutes()).padStart(2, '0')
    return `${year}-${month}-${day} ${hours}:${minutes}`
}

/**
 * 隐藏手机号中间四位
 * @param {string} phone - 手机号
 * @returns {string} 隐藏后的手机号
 */
const maskPhone = (phone) => {
    if (!phone) return '-'
    const phoneStr = String(phone)
    if (phoneStr.length === 11) {
        return phoneStr.replace(/(\d{3})\d{4}(\d{4})/, '$1****$2')
    }
    return phoneStr
}

const showToastMessage = (type, title, message, duration = 3000) => {
    if (toastTimer) {
        clearTimeout(toastTimer)
    }
    toastKey.value++
    toastType.value = type
    toastTitle.value = title
    toastMessage.value = message
    toastDuration.value = duration
    showToast.value = true
    toastTimer = setTimeout(() => {
        hideToast()
    }, duration)
}

const hideToast = () => {
    showToast.value = false
    if (toastTimer) {
        clearTimeout(toastTimer)
        toastTimer = null
    }
}

const showConfirmDialog = (options) => {
    confirmType.value = options.type || 'danger'
    confirmTitle.value = options.title || '确认操作'
    confirmMessage.value = options.message || ''
    confirmBtnText.value = options.btnText || '确定'
    confirmCallback = options.callback || null
    showConfirm.value = true
}

const cancelConfirm = () => {
    showConfirm.value = false
    confirmCallback = null
    pendingDeleteUser = null
}

const confirmAction = () => {
    if (confirmCallback) {
        confirmCallback()
    }
    showConfirm.value = false
}

const handleEdit = (user) => {
    editForm.value = {
        id: user.id,
        nick_name: user.nick_name || '',
        phone: user.phone || '',
        email: user.email || '',
        level: user.level !== undefined ? user.level : 1,
        originalLevel: user.level !== undefined ? user.level : 1
    }
    clearFormErrors()
    showEditModal.value = true
}

const clearFormErrors = () => {
    formErrors.value = {
        nick_name: '',
        phone: '',
        email: ''
    }
}

/**
 * 验证单个字段
 * @param {string} field - 字段名
 * @returns {boolean} 是否验证通过
 */
const validateField = (field) => {
    const rule = formRules[field]
    const value = editForm.value[field]
    
    if (!rule) return true
    
    formErrors.value[field] = ''
    
    if (value && value.trim()) {
        if (rule.minLength && value.length < rule.minLength) {
            formErrors.value[field] = rule.messages.minLength
            return false
        }
        if (rule.maxLength && value.length > rule.maxLength) {
            formErrors.value[field] = rule.messages.maxLength
            return false
        }
        if (rule.pattern && !rule.pattern.test(value)) {
            formErrors.value[field] = rule.messages.pattern
            return false
        }
    }
    
    return true
}

/**
 * 验证整个表单
 * @returns {boolean} 是否验证通过
 */
const validateForm = () => {
    let isValid = true
    const fields = ['nick_name', 'phone', 'email']
    
    fields.forEach(field => {
        if (!validateField(field)) {
            isValid = false
        }
    })
    
    return isValid
}

const closeEditModal = () => {
    showEditModal.value = false
    editForm.value = {
        id: null,
        nick_name: '',
        phone: '',
        email: '',
        level: 1,
        originalLevel: null
    }
    clearFormErrors()
}

const saveEdit = async () => {
    if (!editForm.value.id) return
    
    if (!validateForm()) {
        showToastMessage('warning', '验证失败', '请检查表单中的错误信息')
        return
    }
    
    if (editForm.value.level === 0 && adminCount.value >= 3 && editForm.value.originalLevel !== 0) {
        showToastMessage('warning', '权限限制', '当前团队超级管理员已达上限(最多3个)')
        return
    }
    
    editLoading.value = true
    try {
        const res = await updateUser(editForm.value.id, {
            nick_name: editForm.value.nick_name,
            phone: editForm.value.phone,
            email: editForm.value.email,
            level: editForm.value.level
        })
        if (res.status === 200 || res.msg === '更新用户信息成功') {
            showToastMessage('success', '更新成功', '用户信息已成功更新')
            closeEditModal()
            fetchUserList()
        } else {
            showToastMessage('error', '更新失败', res.msg || '请稍后重试')
        }
    } catch (error) {
        console.error('更新用户失败:', error)
        showToastMessage('error', '更新失败', '请稍后重试')
    } finally {
        editLoading.value = false
    }
}

const handleDelete = async (user) => {
    pendingDeleteUser = user
    showConfirmDialog({
        type: 'danger',
        title: '确认删除',
        message: `确定要删除用户 "${user.username}" 吗？此操作不可撤销。`,
        btnText: '确认删除',
        callback: async () => {
            if (!pendingDeleteUser) return
            deleteLoading.value = true
            try {
                const res = await deleteUser(pendingDeleteUser.id)
                if (res.status === 200 || res.msg === '删除成功') {
                    showToastMessage('success', '删除成功', '用户已被成功删除')
                    fetchUserList()
                } else {
                    showToastMessage('error', '删除失败', res.msg || '请稍后重试')
                }
            } catch (error) {
                console.error('删除用户失败:', error)
                showToastMessage('error', '删除失败', '请稍后重试')
            } finally {
                deleteLoading.value = false
                pendingDeleteUser = null
            }
        }
    })
}

const handleAddUser = () => {
    addForm.value = {
        username: '',
        password: '',
        confirm_password: '',
        nick_name: '',
        phone: '',
        email: '',
        team_id: currentTeamId.value,
        level: 1
    }
    clearAddFormErrors()
    showAddModal.value = true
}

const clearAddFormErrors = () => {
    addFormErrors.value = {
        username: '',
        password: '',
        confirm_password: '',
        nick_name: '',
        phone: '',
        email: ''
    }
}

const validateAddField = (field) => {
    const rule = formRules[field]
    const value = addForm.value[field]
    
    if (!rule) return true
    
    addFormErrors.value[field] = ''
    
    if (field === 'username' || field === 'password') {
        if (!value || !value.trim()) {
            const requiredFields = {
                username: '用户名不能为空',
                password: '密码不能为空'
            }
            addFormErrors.value[field] = requiredFields[field]
            return false
        }
    }
    
    if (value && value.trim()) {
        if (rule.minLength && value.length < rule.minLength) {
            addFormErrors.value[field] = rule.messages.minLength
            return false
        }
        if (rule.maxLength && value.length > rule.maxLength) {
            addFormErrors.value[field] = rule.messages.maxLength
            return false
        }
        if (rule.pattern && !rule.pattern.test(value)) {
            addFormErrors.value[field] = rule.messages.pattern
            return false
        }
    }
    
    return true
}

const validateAddForm = () => {
    let isValid = true
    const requiredFields = ['username', 'password', 'confirm_password', 'phone', 'email']
    
    requiredFields.forEach(field => {
        if (!addForm.value[field] || !addForm.value[field].trim()) {
            const messages = {
                username: '用户名不能为空',
                password: '密码不能为空',
                confirm_password: '确认密码不能为空',
                phone: '手机号不能为空',
                email: '邮箱不能为空'
            }
            addFormErrors.value[field] = messages[field]
            isValid = false
        }
    })
    
    if (addForm.value.password && addForm.value.confirm_password) {
        if (addForm.value.password !== addForm.value.confirm_password) {
            addFormErrors.value.confirm_password = '两次密码不一致'
            isValid = false
        }
    }
    
    const optionalFields = ['nick_name']
    optionalFields.forEach(field => {
        if (addForm.value[field] && addForm.value[field].trim()) {
            if (!validateAddField(field)) {
                isValid = false
            }
        }
    })
    
    const mustValidateFields = ['username', 'password', 'phone', 'email']
    mustValidateFields.forEach(field => {
        if (!validateAddField(field)) {
            isValid = false
        }
    })
    
    return isValid
}

const closeAddModal = () => {
    showAddModal.value = false
    addForm.value = {
        username: '',
        password: '',
        confirm_password: '',
        nick_name: '',
        phone: '',
        email: '',
        team_id: currentTeamId.value,
        level: 1
    }
    clearAddFormErrors()
}

const saveAddUser = async () => {
    if (!validateAddForm()) {
        showToastMessage('warning', '验证失败', '请检查表单中的错误信息')
        return
    }
    
    if (addForm.value.level === 0 && adminCount.value >= 3) {
        showToastMessage('warning', '权限限制', '当前团队超级管理员已达上限(最多3个)')
        return
    }
    
    addLoading.value = true
    try {
        const res = await addUser({
            username: addForm.value.username,
            password: addForm.value.password,
            confirm_password: addForm.value.confirm_password,
            nick_name: addForm.value.nick_name,
            phone: addForm.value.phone,
            email: addForm.value.email,
            team_id: addForm.value.team_id,
            level: addForm.value.level
        })
        if (res.status === 200 || res.msg === '注册成功') {
            showToastMessage('success', '添加成功', '新用户已成功创建')
            closeAddModal()
            fetchUserList()
        } else {
            showToastMessage('error', '添加失败', res.msg || '请稍后重试')
        }
    } catch (error) {
        console.error('添加用户失败:', error)
        showToastMessage('error', '添加失败', '请稍后重试')
    } finally {
        addLoading.value = false
    }
}

/**
 * 显示拉入团队弹窗
 */
const showInviteModalFunc = () => {
    inviteForm.value = {
        username: '',
        level: 1
    }
    showInviteModal.value = true
}

/**
 * 关闭拉入团队弹窗
 */
const closeInviteModal = () => {
    showInviteModal.value = false
    inviteForm.value = {
        username: '',
        level: 1
    }
}

/**
 * 确认拉入团队
 */
const confirmInvite = async () => {
    if (!inviteForm.value.username || !inviteForm.value.username.trim()) {
        showToastMessage('warning', '提示', '请输入要拉入的用户名')
        return
    }
    
    inviteLoading.value = true
    try {
        const searchRes = await searchUserByUsername(inviteForm.value.username.trim())
        console.log('searchRes:', searchRes)
        
        if (searchRes.status !== 200) {
            showToastMessage('error', '查询失败', searchRes.msg || '未找到该用户')
            inviteLoading.value = false
            return
        }
        
        if (searchRes.already_in_team) {
            showToastMessage('warning', '提示', '该用户已在当前团队中')
            inviteLoading.value = false
            return
        }
        
        const targetUser = searchRes.data
        console.log('targetUser:', targetUser)
        
        if (!targetUser) {
            showToastMessage('error', '查询失败', '未找到该用户数据')
            inviteLoading.value = false
            return
        }
        
        if (inviteForm.value.level === 0 && adminCount.value >= 3) {
            showToastMessage('warning', '权限限制', '当前团队超级管理员已达上限(最多3个)')
            inviteLoading.value = false
            return
        }
        
        const inviteRes = await inviteToTeam({
            user_id: targetUser.id,
            level: inviteForm.value.level
        })
        console.log('inviteRes:', inviteRes)
        
        if (inviteRes.status === 200) {
            showToastMessage('success', '邀请已发送', '邀请已发送，等待对方确认')
            closeInviteModal()
            fetchUserList()
        } else {
            showToastMessage('error', '邀请失败', inviteRes.msg || '请稍后重试')
        }
    } catch (error) {
        console.error('邀请用户失败:', error)
        showToastMessage('error', '邀请失败', error.response?.data?.msg || error.message || '请稍后重试')
    } finally {
        inviteLoading.value = false
    }
}

/**
 * 处理退出团队
 */
const handleLeaveTeam = () => {
    showConfirmDialog({
        type: 'danger',
        title: '退出团队',
        message: '确定要退出当前团队吗？退出后将无法访问团队相关数据。',
        btnText: '确认退出',
        callback: async () => {
            try {
                const res = await leaveTeam()
                if (res.status === 200) {
                    showToastMessage('success', '退出成功', '您已成功退出团队')
                    if (res.data && res.data.user) {
                        store.dispatch('setUser', res.data.user)
                        localStorage.setItem('user', JSON.stringify(res.data.user))
                        localStorage.setItem('level', res.data.user.level)
                    } else {
                        const currentUser = store.getters.user
                        if (currentUser) {
                            const updatedUser = { ...currentUser, team_id: null, team_name: null, level: 1 }
                            store.dispatch('setUser', updatedUser)
                            localStorage.setItem('user', JSON.stringify(updatedUser))
                            localStorage.setItem('level', '1')
                        }
                    }
                    userList.value = []
                    total.value = 0
                } else {
                    showToastMessage('error', '退出失败', res.msg || '请稍后重试')
                }
            } catch (error) {
                console.error('退出团队失败:', error)
                showToastMessage('error', '退出失败', '请稍后重试')
            }
        }
    })
}

/**
 * 处理踢出团队成员
 * @param {Object} user - 用户对象
 */
const handleKick = (user) => {
    showConfirmDialog({
        type: 'danger',
        title: '踢出团队',
        message: `确定要将用户 "${user.username}" 踢出团队吗？该用户将失去团队相关权限。`,
        btnText: '确认踢出',
        callback: async () => {
            try {
                const res = await kickFromTeam(user.id)
                if (res.status === 200) {
                    showToastMessage('success', '踢出成功', res.msg || '用户已被踢出团队')
                    fetchUserList()
                } else {
                    showToastMessage('error', '踢出失败', res.msg || '请稍后重试')
                }
            } catch (error) {
                console.error('踢出用户失败:', error)
                showToastMessage('error', '踢出失败', '请稍后重试')
            }
        }
    })
}

onMounted(() => {
    fetchUserList()
})
</script>

<style scoped>
* {
    margin: 0;
    padding: 0;
    box-sizing: border-box;
}

.user-list-content {
    font-family: 'Microsoft YaHei', sans-serif;
    flex: 1;
    display: flex;
    flex-direction: column;
    overflow: hidden;
}

.content-body {
    flex: 1;
    padding: 20px;
    display: flex;
    flex-direction: column;
    overflow: hidden;
}

.page-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 20px;
    background-color: white;
    padding: 20px;
    border-radius: 8px;
    box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
}

.page-header h3 {
    font-size: 18px;
    font-weight: 600;
    color: #333;
}

.header-actions {
    display: flex;
    align-items: center;
    gap: 12px;
}

.btn-primary {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    gap: 6px;
    padding: 10px 20px;
    background: linear-gradient(135deg, #3498db 0%, #2980b9 100%);
    color: white;
    border: none;
    border-radius: 8px;
    font-size: 14px;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    box-shadow: 0 4px 12px rgba(52, 152, 219, 0.3);
    position: relative;
    overflow: hidden;
}

.btn-primary::before {
    content: '';
    position: absolute;
    top: 0;
    left: -100%;
    width: 100%;
    height: 100%;
    background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.2), transparent);
    transition: left 0.5s ease;
}

.btn-primary:hover {
    background: linear-gradient(135deg, #2980b9 0%, #3498db 100%);
    box-shadow: 0 6px 16px rgba(52, 152, 219, 0.4);
    transform: translateY(-2px);
}

.btn-primary:hover::before {
    left: 100%;
}

.btn-primary:active {
    transform: translateY(0);
    box-shadow: 0 2px 8px rgba(52, 152, 219, 0.3);
}

.btn-success {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    gap: 6px;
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

.btn-success::before {
    content: '';
    position: absolute;
    top: 0;
    left: -100%;
    width: 100%;
    height: 100%;
    background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.2), transparent);
    transition: left 0.5s ease;
}

.btn-success:hover {
    background: linear-gradient(135deg, #219a52 0%, #27ae60 100%);
    box-shadow: 0 6px 16px rgba(39, 174, 96, 0.4);
    transform: translateY(-2px);
}

.btn-success:hover::before {
    left: 100%;
}

.btn-success:active {
    transform: translateY(0);
    box-shadow: 0 2px 8px rgba(39, 174, 96, 0.3);
}

.btn-danger {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    gap: 6px;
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

.btn-danger::before {
    content: '';
    position: absolute;
    top: 0;
    left: -100%;
    width: 100%;
    height: 100%;
    background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.2), transparent);
    transition: left 0.5s ease;
}

.btn-danger:hover {
    background: linear-gradient(135deg, #ee5a5a 0%, #ff6b6b 100%);
    box-shadow: 0 6px 16px rgba(255, 107, 107, 0.4);
    transform: translateY(-2px);
}

.btn-danger:hover::before {
    left: 100%;
}

.btn-danger:active {
    transform: translateY(0);
    box-shadow: 0 2px 8px rgba(255, 107, 107, 0.3);
}

.btn-icon {
    font-size: 16px;
    font-weight: bold;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 16px;
    height: 16px;
}

.btn-icon svg {
    display: block;
    stroke-width: 2.5;
}

.search-box {
    display: flex;
    gap: 10px;
}

.search-input {
    padding: 10px 16px;
    border: 2px solid #e0e0e0;
    border-radius: 8px;
    font-size: 14px;
    width: 220px;
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    background: #fff;
}

.search-input:focus {
    outline: none;
    border-color: #3498db;
    box-shadow: 0 0 0 3px rgba(52, 152, 219, 0.1);
}

.search-input::placeholder {
    color: #999;
}

.search-btn {
    padding: 10px 20px;
    background: linear-gradient(135deg, #3498db 0%, #2980b9 100%);
    color: white;
    border: none;
    border-radius: 8px;
    font-size: 14px;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    box-shadow: 0 4px 12px rgba(52, 152, 219, 0.3);
}

.search-btn:hover {
    background: linear-gradient(135deg, #2980b9 0%, #3498db 100%);
    box-shadow: 0 6px 16px rgba(52, 152, 219, 0.4);
    transform: translateY(-2px);
}

.search-btn:active {
    transform: translateY(0);
    box-shadow: 0 2px 8px rgba(52, 152, 219, 0.3);
}

.clear-btn {
    padding: 10px 16px;
    background: linear-gradient(135deg, #ff6b6b 0%, #ee5a5a 100%);
    color: white;
    border: none;
    border-radius: 8px;
    font-size: 14px;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    box-shadow: 0 4px 12px rgba(255, 107, 107, 0.3);
    margin-left: -40px;
    margin-right: 10px;
}

.clear-btn:hover {
    background: linear-gradient(135deg, #ee5a5a 0%, #ff6b6b 100%);
    box-shadow: 0 6px 16px rgba(255, 107, 107, 0.4);
    transform: translateY(-2px);
}

.clear-btn:active {
    transform: translateY(0);
    box-shadow: 0 2px 8px rgba(255, 107, 107, 0.3);
}

.table-container {
    flex: 1;
    background-color: white;
    border-radius: 8px;
    box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
    overflow: auto;
}

.user-table {
    width: 100%;
    border-collapse: collapse;
}

.user-table thead th {
    background-color: #f8f9fa;
    padding: 15px 12px;
    text-align: left;
    font-size: 14px;
    font-weight: 600;
    color: #333;
    border-bottom: 2px solid #e0e0e0;
}

.user-table tbody tr {
    height: 50px;
}

.user-table tbody td {
    padding: 14px 12px;
    font-size: 14px;
    color: #555;
    border-bottom: 1px solid #f0f0f0;
    height: 50px;
}

.user-table tbody tr:hover {
    background-color: #fafafa;
}

.empty-data {
    text-align: center;
    padding: 40px;
    color: #999;
}

.loading-text {
    color: #3498db;
}

.no-data {
    color: #999;
}

.action-btn {
    padding: 8px 16px;
    border: none;
    border-radius: 8px;
    font-size: 13px;
    font-weight: 600;
    cursor: pointer;
    margin-right: 8px;
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    display: inline-flex;
    align-items: center;
    gap: 6px;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.12);
    position: relative;
    overflow: hidden;
}

.action-btn::before {
    content: '';
    position: absolute;
    top: 0;
    left: -100%;
    width: 100%;
    height: 100%;
    background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.3), transparent);
    transition: left 0.5s ease;
}

.action-btn:hover::before {
    left: 100%;
}

.edit-btn {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    box-shadow: 0 4px 10px rgba(102, 126, 234, 0.35);
}

.edit-btn:hover {
    background: linear-gradient(135deg, #764ba2 0%, #667eea 100%);
    box-shadow: 0 6px 14px rgba(102, 126, 234, 0.45);
    transform: translateY(-2px);
}

.edit-btn:active {
    transform: translateY(0);
    box-shadow: 0 2px 6px rgba(102, 126, 234, 0.3);
}

.delete-btn {
    background: linear-gradient(135deg, #ff6b6b 0%, #ee5a5a 100%);
    color: white;
    box-shadow: 0 4px 10px rgba(255, 107, 107, 0.35);
}

.delete-btn:hover {
    background: linear-gradient(135deg, #ee5a5a 0%, #ff6b6b 100%);
    box-shadow: 0 6px 14px rgba(255, 107, 107, 0.45);
    transform: translateY(-2px);
}

.delete-btn:active {
    transform: translateY(0);
    box-shadow: 0 2px 6px rgba(255, 107, 107, 0.3);
}

.kick-btn {
    background: linear-gradient(135deg, #ff9f43 0%, #ee5a24 100%);
    color: white;
    box-shadow: 0 4px 10px rgba(238, 90, 36, 0.35);
}

.kick-btn:hover {
    background: linear-gradient(135deg, #ee5a24 0%, #ff9f43 100%);
    box-shadow: 0 6px 14px rgba(238, 90, 36, 0.45);
    transform: translateY(-2px);
}

.kick-btn:active {
    transform: translateY(0);
    box-shadow: 0 2px 6px rgba(238, 90, 36, 0.3);
}

.readonly-tip {
    color: #999;
    font-size: 12px;
    font-style: italic;
}

.pagination {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-top: 20px;
    padding: 15px 20px;
    background-color: white;
    border-radius: 8px;
    box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
    flex-shrink: 0;
}

.pagination-info {
    font-size: 14px;
    color: #666;
}

.pagination-btns {
    display: flex;
    gap: 10px;
}

.page-btn {
    padding: 8px 16px;
    background: linear-gradient(135deg, #ffffff 0%, #f8f9fa 100%);
    border: 1px solid #e0e0e0;
    border-radius: 8px;
    font-size: 14px;
    font-weight: 600;
    color: #333;
    cursor: pointer;
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
}

.page-btn:hover:not(:disabled) {
    background: linear-gradient(135deg, #3498db 0%, #2980b9 100%);
    border-color: #3498db;
    color: white;
    box-shadow: 0 4px 12px rgba(52, 152, 219, 0.3);
    transform: translateY(-2px);
}

.page-btn:disabled {
    background: linear-gradient(135deg, #f5f5f5 0%, #e8e8e8 100%);
    color: #ccc;
    cursor: not-allowed;
    box-shadow: none;
}

.modal-overlay {
    position: fixed;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background-color: rgba(15, 23, 42, 0.6);
    backdrop-filter: blur(8px);
    display: flex;
    justify-content: center;
    align-items: center;
    z-index: 1000;
}

.modal-content {
    background: linear-gradient(145deg, #ffffff 0%, #f8fafc 100%);
    border-radius: 20px;
    width: 550px;
    max-width: 90%;
    box-shadow: 
        0 25px 50px -12px rgba(0, 0, 0, 0.25),
        0 0 0 1px rgba(255, 255, 255, 0.1) inset;
    animation: modalSlideIn 0.4s cubic-bezier(0.34, 1.56, 0.64, 1);
}

@keyframes modalSlideIn {
    from {
        opacity: 0;
        transform: translateY(-30px) scale(0.95);
    }
    to {
        opacity: 1;
        transform: translateY(0) scale(1);
    }
}

.modal-content.add-modal {
    width: 650px;
}

.invite-modal {
    width: 480px;
}

.modal-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 20px 24px;
    border-bottom: 1px solid rgba(0, 0, 0, 0.06);
    position: relative;
}

.modal-header::before {
    content: '';
    position: absolute;
    top: 0;
    left: 24px;
    right: 24px;
    height: 3px;
    background: linear-gradient(90deg, #8b5cf6, #6366f1, #3b82f6);
    border-radius: 0 0 3px 3px;
}

.modal-header h3 {
    font-size: 18px;
    font-weight: 600;
    color: #1e293b;
    margin: 0;
    display: flex;
    align-items: center;
    gap: 8px;
}

.modal-close {
    background: none;
    border: none;
    font-size: 22px;
    color: #94a3b8;
    cursor: pointer;
    padding: 4px;
    line-height: 1;
    transition: all 0.3s cubic-bezier(0.34, 1.56, 0.64, 1);
    border-radius: 8px;
    display: flex;
    align-items: center;
    justify-content: center;
}

.modal-close:hover {
    color: #ef4444;
    transform: rotate(90deg);
    background: rgba(239, 68, 68, 0.1);
}

.modal-body {
    padding: 25px 30px;
}

.form-group {
    margin-bottom: 20px;
}

.form-group:last-child {
    margin-bottom: 0;
}

.form-group.half {
    flex: 1;
    margin-bottom: 0;
}

.form-row {
    display: flex;
    gap: 20px;
    margin-bottom: 20px;
}

.form-row .form-group {
    margin-bottom: 0;
}

.form-group label {
    display: block;
    font-size: 14px;
    color: #333;
    margin-bottom: 8px;
    font-weight: 500;
}

.form-group label .required {
    color: #e74c3c;
    margin-left: 2px;
}

.field-hint {
    font-size: 12px;
    color: #999;
    font-weight: normal;
    margin-left: 4px;
}

.form-input {
    width: 100%;
    padding: 12px 16px;
    border: 2px solid #e2e8f0;
    border-radius: 10px;
    font-size: 15px;
    transition: all 0.3s cubic-bezier(0.34, 1.56, 0.64, 1);
    background: #fff;
}

.form-input:focus {
    outline: none;
    border-color: #8b5cf6;
    box-shadow: 0 0 0 4px rgba(139, 92, 246, 0.15), 0 0 20px rgba(139, 92, 246, 0.1);
    transform: translateY(-1px);
}

.form-input.input-error {
    border-color: #ef4444;
    background-color: #fef2f2;
    animation: inputShake 0.4s ease-out;
}

.form-input.input-error:focus {
    box-shadow: 0 0 0 4px rgba(239, 68, 68, 0.15);
}

@keyframes inputShake {
    0%, 100% { transform: translateX(0); }
    20% { transform: translateX(-6px); }
    40% { transform: translateX(6px); }
    60% { transform: translateX(-4px); }
    80% { transform: translateX(4px); }
}

.form-select {
    appearance: none;
    background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='12' height='12' viewBox='0 0 12 12'%3E%3Cpath fill='%23666' d='M6 8L1 3h10z'/%3E%3C/svg%3E");
    background-repeat: no-repeat;
    background-position: right 14px center;
    padding-right: 40px;
    cursor: pointer;
}

.form-select:focus {
    border-color: #8b5cf6;
    box-shadow: 0 0 0 4px rgba(139, 92, 246, 0.15);
}

.form-select:disabled {
    background-color: #f5f7fa;
    cursor: not-allowed;
    color: #999;
}

.warning-text {
    color: #e6a23c !important;
    background-color: #fdf6ec;
    padding: 4px 8px;
    border-radius: 4px;
    display: inline-block;
    margin-top: 4px;
}

.readonly-field {
    background-color: #f5f7fa;
    color: #606266;
    cursor: not-allowed;
    min-height: 44px;
    display: flex;
    align-items: center;
}

.error-message {
    display: block;
    color: #e74c3c;
    font-size: 12px;
    margin-top: 6px;
    padding-left: 2px;
    animation: errorShakeText 0.3s ease-out;
}

.required {
    color: #e74c3c;
    margin-left: 2px;
}

@keyframes errorShakeText {
    0%, 100% { transform: translateX(0); }
    25% { transform: translateX(-2px); }
    75% { transform: translateX(2px); }
}

.modal-footer {
    display: flex;
    justify-content: flex-end;
    gap: 12px;
    padding: 18px 30px;
    border-top: 1px solid #e0e0e0;
}

.btn-cancel {
    padding: 12px 28px;
    background: linear-gradient(135deg, #ffffff 0%, #f8f9fa 100%);
    border: 2px solid #e0e0e0;
    border-radius: 10px;
    font-size: 14px;
    font-weight: 600;
    color: #666;
    cursor: pointer;
    transition: all 0.3s cubic-bezier(0.34, 1.56, 0.64, 1);
    box-shadow: 0 2px 6px rgba(0, 0, 0, 0.08);
}

.btn-cancel:hover {
    background: linear-gradient(135deg, #f8f9fa 0%, #e8e8e8 100%);
    border-color: #d0d0d0;
    color: #333;
    transform: translateY(-2px);
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.12);
}

.btn-save {
    padding: 12px 28px;
    background: linear-gradient(135deg, #8b5cf6 0%, #6366f1 100%);
    border: none;
    border-radius: 10px;
    font-size: 14px;
    font-weight: 600;
    color: white;
    cursor: pointer;
    transition: all 0.3s cubic-bezier(0.34, 1.56, 0.64, 1);
    box-shadow: 0 4px 14px rgba(139, 92, 246, 0.35);
    position: relative;
    overflow: hidden;
}

.btn-save::before {
    content: '';
    position: absolute;
    top: 0;
    left: -100%;
    width: 100%;
    height: 100%;
    background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.2), transparent);
    transition: left 0.5s ease;
}

.btn-save:hover:not(:disabled) {
    background: linear-gradient(135deg, #7c3aed 0%, #4f46e5 100%);
    transform: translateY(-2px);
    box-shadow: 0 6px 20px rgba(139, 92, 246, 0.45);
}

.btn-save:hover:not(:disabled)::before {
    left: 100%;
}

.btn-save:active:not(:disabled) {
    transform: translateY(0);
}

.btn-save:disabled {
    background: linear-gradient(135deg, #a78bfa 0%, #a5b4fc 100%);
    cursor: not-allowed;
    box-shadow: none;
    transform: none;
}

.custom-toast {
    position: fixed;
    top: 24px;
    right: 24px;
    min-width: 320px;
    max-width: 420px;
    background: #fff;
    border-radius: 12px;
    box-shadow: 0 8px 32px rgba(0, 0, 0, 0.12), 0 4px 12px rgba(0, 0, 0, 0.08);
    padding: 16px 20px;
    display: flex;
    align-items: flex-start;
    gap: 14px;
    z-index: 9999;
    overflow: hidden;
}

.custom-toast.success {
    border-left: 4px solid #10b981;
}

.custom-toast.error {
    border-left: 4px solid #ef4444;
}

.custom-toast.warning {
    border-left: 4px solid #f59e0b;
}

.toast-icon {
    flex-shrink: 0;
    width: 36px;
    height: 36px;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
}

.success-icon {
    width: 36px;
    height: 36px;
    background: linear-gradient(135deg, #10b981 0%, #059669 100%);
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    animation: successPulse 0.6s ease-out;
}

.success-icon svg {
    width: 20px;
    height: 20px;
    color: white;
}

.success-icon .check-path {
    stroke-dasharray: 30;
    stroke-dashoffset: 30;
    animation: drawCheck 0.4s ease-out 0.2s forwards;
}

.error-icon {
    width: 36px;
    height: 36px;
    background: linear-gradient(135deg, #ef4444 0%, #dc2626 100%);
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    animation: errorShake 0.5s ease-out;
}

.error-icon svg {
    width: 20px;
    height: 20px;
    color: white;
}

.error-icon .cross-path-left,
.error-icon .cross-path-right {
    stroke-dasharray: 20;
    stroke-dashoffset: 20;
    animation: drawCross 0.3s ease-out forwards;
}

.error-icon .cross-path-right {
    animation-delay: 0.15s;
}

.warning-icon {
    width: 36px;
    height: 36px;
    background: linear-gradient(135deg, #f59e0b 0%, #d97706 100%);
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    animation: warningBounce 0.5s ease-out;
}

.warning-icon svg {
    width: 20px;
    height: 20px;
    color: white;
}

.toast-content {
    flex: 1;
    min-width: 0;
}

.toast-title {
    font-size: 15px;
    font-weight: 600;
    color: #1f2937;
    margin-bottom: 4px;
}

.toast-message {
    font-size: 13px;
    color: #6b7280;
    line-height: 1.5;
}

.toast-close {
    flex-shrink: 0;
    width: 24px;
    height: 24px;
    border: none;
    background: transparent;
    color: #9ca3af;
    font-size: 16px;
    cursor: pointer;
    border-radius: 4px;
    display: flex;
    align-items: center;
    justify-content: center;
    transition: all 0.2s ease;
}

.toast-close:hover {
    background: #f3f4f6;
    color: #374151;
}

.toast-progress {
    position: absolute;
    bottom: 0;
    left: 0;
    right: 0;
    height: 3px;
    background: rgba(0, 0, 0, 0.05);
    overflow: hidden;
    border-radius: 0 0 12px 12px;
}

.progress-bar {
    height: 100%;
    transform-origin: left center;
    animation: progressShrink linear forwards;
}

.custom-toast.success .progress-bar {
    background: linear-gradient(90deg, #10b981, #059669);
}

.custom-toast.error .progress-bar {
    background: linear-gradient(90deg, #ef4444, #dc2626);
}

.custom-toast.warning .progress-bar {
    background: linear-gradient(90deg, #f59e0b, #d97706);
}

@keyframes progressShrink {
    from { transform: scaleX(1); }
    to { transform: scaleX(0); }
}

@keyframes successPulse {
    0% { transform: scale(0); opacity: 0; }
    50% { transform: scale(1.2); }
    100% { transform: scale(1); opacity: 1; }
}

@keyframes drawCheck {
    to { stroke-dashoffset: 0; }
}

@keyframes errorShake {
    0%, 100% { transform: translateX(0); }
    20% { transform: translateX(-4px); }
    40% { transform: translateX(4px); }
    60% { transform: translateX(-4px); }
    80% { transform: translateX(4px); }
}

@keyframes drawCross {
    to { stroke-dashoffset: 0; }
}

@keyframes warningBounce {
    0%, 100% { transform: translateY(0); }
    50% { transform: translateY(-4px); }
}

.toast-enter-active {
    animation: toastIn 0.4s cubic-bezier(0.34, 1.56, 0.64, 1);
}

.toast-leave-active {
    animation: toastOut 0.3s ease-in;
}

@keyframes toastIn {
    from {
        opacity: 0;
        transform: translateX(100%) scale(0.8);
    }
    to {
        opacity: 1;
        transform: translateX(0) scale(1);
    }
}

@keyframes toastOut {
    from {
        opacity: 1;
        transform: translateX(0) scale(1);
    }
    to {
        opacity: 0;
        transform: translateX(100%) scale(0.8);
    }
}

.confirm-overlay {
    position: fixed;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background: rgba(15, 23, 42, 0.6);
    backdrop-filter: blur(8px);
    display: flex;
    justify-content: center;
    align-items: center;
    z-index: 9998;
}

.confirm-modal {
    background: linear-gradient(145deg, #ffffff 0%, #f8fafc 100%);
    border-radius: 20px;
    padding: 36px 40px;
    max-width: 420px;
    width: 90%;
    text-align: center;
    box-shadow: 
        0 25px 50px -12px rgba(0, 0, 0, 0.25),
        0 0 0 1px rgba(255, 255, 255, 0.1) inset;
}

.confirm-icon-wrapper {
    margin-bottom: 20px;
}

.confirm-icon {
    width: 64px;
    height: 64px;
    margin: 0 auto;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
}

.confirm-icon.danger {
    background: linear-gradient(135deg, #fef2f2 0%, #fee2e2 100%);
    animation: dangerPulse 1s ease-in-out infinite;
}

.confirm-icon.danger svg {
    width: 32px;
    height: 32px;
    color: #ef4444;
}

.confirm-icon.info {
    background: linear-gradient(135deg, #eff6ff 0%, #dbeafe 100%);
    animation: infoPulse 1s ease-in-out infinite;
}

.confirm-icon.info svg {
    width: 32px;
    height: 32px;
    color: #3b82f6;
}

@keyframes dangerPulse {
    0%, 100% { box-shadow: 0 0 0 0 rgba(239, 68, 68, 0.4); }
    50% { box-shadow: 0 0 0 12px rgba(239, 68, 68, 0); }
}

@keyframes infoPulse {
    0%, 100% { box-shadow: 0 0 0 0 rgba(59, 130, 246, 0.4); }
    50% { box-shadow: 0 0 0 12px rgba(59, 130, 246, 0); }
}

.confirm-title {
    font-size: 20px;
    font-weight: 600;
    color: #1f2937;
    margin-bottom: 12px;
}

.confirm-message {
    font-size: 14px;
    color: #6b7280;
    line-height: 1.6;
    margin-bottom: 28px;
}

.confirm-buttons {
    display: flex;
    gap: 12px;
    justify-content: center;
}

.confirm-btn {
    padding: 14px 32px;
    border-radius: 12px;
    font-size: 14px;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.3s cubic-bezier(0.34, 1.56, 0.64, 1);
    border: none;
    position: relative;
    overflow: hidden;
}

.confirm-btn::before {
    content: '';
    position: absolute;
    top: 50%;
    left: 50%;
    width: 0;
    height: 0;
    background: rgba(255, 255, 255, 0.2);
    border-radius: 50%;
    transform: translate(-50%, -50%);
    transition: width 0.4s ease, height 0.4s ease;
}

.confirm-btn:hover::before {
    width: 200px;
    height: 200px;
}

.confirm-btn.cancel {
    background: linear-gradient(145deg, #ffffff 0%, #f1f5f9 100%);
    color: #64748b;
    border: 2px solid #e2e8f0;
}

.confirm-btn.cancel:hover {
    background: linear-gradient(145deg, #f8fafc 0%, #e2e8f0 100%);
    border-color: #cbd5e1;
    transform: translateY(-2px);
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
}

.confirm-btn.confirm {
    color: white;
}

.confirm-btn.confirm.danger {
    background: linear-gradient(135deg, #ef4444 0%, #dc2626 100%);
    box-shadow: 0 4px 14px rgba(239, 68, 68, 0.35);
}

.confirm-btn.confirm.danger:hover {
    transform: translateY(-2px);
    box-shadow: 0 6px 20px rgba(239, 68, 68, 0.45);
}

.confirm-btn.confirm.info {
    background: linear-gradient(135deg, #3b82f6 0%, #2563eb 100%);
    box-shadow: 0 4px 14px rgba(59, 130, 246, 0.35);
}

.confirm-btn.confirm.info:hover {
    transform: translateY(-2px);
    box-shadow: 0 6px 20px rgba(59, 130, 246, 0.45);
}

.confirm-enter-active {
    animation: confirmIn 0.3s cubic-bezier(0.34, 1.56, 0.64, 1);
}

.confirm-leave-active {
    animation: confirmOut 0.2s ease-in;
}

@keyframes confirmIn {
    from {
        opacity: 0;
        transform: scale(0.9);
    }
    to {
        opacity: 1;
        transform: scale(1);
    }
}

@keyframes confirmOut {
    from {
        opacity: 1;
        transform: scale(1);
    }
    to {
        opacity: 0;
        transform: scale(0.9);
    }
}

@media (max-width: 768px) {
    .page-header {
        flex-direction: column;
        gap: 15px;
        align-items: flex-start;
    }
    
    .search-input {
        width: 180px;
    }
    
    .user-table thead th,
    .user-table tbody td {
        padding: 10px 8px;
        font-size: 12px;
    }
    
    .pagination {
        flex-direction: column;
        gap: 15px;
    }
}
</style>
