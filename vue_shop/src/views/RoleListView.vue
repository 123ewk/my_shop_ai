<template>
    <div class="role-list-content">
        <div class="content-body">
            <div class="page-header">
                <h3>成员权限</h3>
                <div class="header-actions">
                    <button class="btn-primary invite-btn" @click="openInviteModal" v-if="canWrite">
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
                </div>
            </div>

            <div class="permission-guide">
                <div class="guide-item admin">
                    <span class="guide-badge">超级管理员</span>
                    <span class="guide-desc">拥有所有权限，可执行增删改查等全部操作</span>
                </div>
                <div class="guide-item readonly">
                    <span class="guide-badge">只读用户</span>
                    <span class="guide-desc">仅可查看数据，禁止新增、修改、删除操作</span>
                </div>
                <div class="guide-item none">
                    <span class="guide-badge">无权限</span>
                    <span class="guide-desc">无法访问系统后台，所有操作均被拒绝</span>
                </div>
            </div>

            <div class="table-container">
                <table class="role-table">
                    <thead>
                        <tr>
                            <th>成员名</th>
                            <th>权限</th>
                            <th>操作</th>
                        </tr>
                    </thead>
                    <tbody v-if="userList.length > 0">
                        <tr v-for="user in userList" :key="user.id">
                            <td>{{ user.username }}</td>
                            <td>
                                <span class="level-badge" :class="getLevelClass(user.level)">
                                    {{ getLevelText(user.level) }}
                                </span>
                            </td>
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
                            <td colspan="3" class="empty-data">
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
                    <h3>编辑用户权限</h3>
                    <button class="modal-close" @click="closeEditModal">&times;</button>
                </div>
                <div class="modal-body">
                    <div class="form-group">
                        <label>用户名</label>
                        <div class="form-input readonly-field">{{ editForm.username }}</div>
                    </div>
                    <div class="form-group">
                        <label>权限等级 <span class="required">*</span></label>
                        <select v-model="editForm.level" class="form-input" :disabled="isEditingSelf">
                            <option :value="0">超级管理员</option>
                            <option :value="1">只读用户</option>
                            <option :value="-1">无权限</option>
                        </select>
                        <span class="field-hint" v-if="isEditingSelf">无法修改自己的权限</span>
                        <span class="field-hint" v-else>超级管理员拥有所有权限，只读用户仅能查看数据，无权限用户无法访问系统</span>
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
                        <label>权限等级 <span class="required">*</span></label>
                        <select v-model="addForm.level" class="form-input">
                            <option :value="0">超级管理员</option>
                            <option :value="1">只读用户</option>
                            <option :value="-1">无权限</option>
                        </select>
                        <span class="field-hint">超级管理员拥有所有权限，只读用户仅能查看数据，无权限用户无法访问系统</span>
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
                        <span class="field-hint">输入已存在但未加入团队的用户名</span>
                    </div>
                    <div class="form-group">
                        <label>权限等级 <span class="required">*</span></label>
                        <select v-model="inviteForm.level" class="form-input">
                            <option :value="0">超级管理员</option>
                            <option :value="1">只读用户</option>
                            <option :value="-1">无权限</option>
                        </select>
                        <span class="field-hint">超级管理员拥有所有权限，只读用户仅能查看数据</span>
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
import { ref, onMounted, computed } from 'vue'
import { useStore } from 'vuex'
import { getUserList, updateUser, deleteUser, addUser, searchUserByUsername, inviteToTeam, kickFromTeam } from '../api/index'

const store = useStore()

const canWrite = computed(() => store.getters.canWrite)
const currentUser = computed(() => store.getters.user)
const isAdmin = computed(() => currentUser.value?.level === 0)
const userList = ref([])
const loading = ref(false)
const currentPage = ref(1)
const pageSize = ref(10)
const total = ref(0)

const showEditModal = ref(false)
const isEditingSelf = ref(false)
const editForm = ref({
    id: null,
    username: '',
    level: 1
})
const editLoading = ref(false)
const deleteLoading = ref(false)

const showAddModal = ref(false)
const addForm = ref({
    username: '',
    password: '',
    confirm_password: '',
    level: 1
})
const addLoading = ref(false)

const showInviteModal = ref(false)
const inviteForm = ref({
    username: '',
    level: 1
})
const inviteLoading = ref(false)

const addFormErrors = ref({
    username: '',
    password: '',
    confirm_password: ''
})

const formRules = {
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
 * 获取权限等级对应的文本
 * @param {number} level - 权限等级
 * @returns {string} 权限文本
 */
const getLevelText = (level) => {
    switch (level) {
        case 0:
            return '超级管理员'
        case 1:
            return '只读用户'
        default:
            return '无权限'
    }
}

/**
 * 获取权限等级对应的样式类名
 * @param {number} level - 权限等级
 * @returns {string} 样式类名
 */
const getLevelClass = (level) => {
    switch (level) {
        case 0:
            return 'level-admin'
        case 1:
            return 'level-readonly'
        default:
            return 'level-none'
    }
}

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

/**
 * 获取用户列表
 */
const fetchUserList = async () => {
    loading.value = true
    try {
        const res = await getUserList({
            pnum: currentPage.value,
            psize: pageSize.value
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

/**
 * 切换页码
 * @param {number} page - 页码
 */
const changePage = (page) => {
    currentPage.value = page
    fetchUserList()
}

/**
 * 显示Toast消息
 * @param {string} type - 消息类型
 * @param {string} title - 标题
 * @param {string} message - 消息内容
 * @param {number} duration - 持续时间
 */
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

/**
 * 隐藏Toast
 */
const hideToast = () => {
    showToast.value = false
    if (toastTimer) {
        clearTimeout(toastTimer)
        toastTimer = null
    }
}

/**
 * 显示确认对话框
 * @param {Object} options - 配置选项
 */
const showConfirmDialog = (options) => {
    confirmType.value = options.type || 'danger'
    confirmTitle.value = options.title || '确认操作'
    confirmMessage.value = options.message || ''
    confirmBtnText.value = options.btnText || '确定'
    confirmCallback = options.callback || null
    showConfirm.value = true
}

/**
 * 取消确认
 */
const cancelConfirm = () => {
    showConfirm.value = false
    confirmCallback = null
    pendingDeleteUser = null
}

/**
 * 确认操作
 */
const confirmAction = () => {
    if (confirmCallback) {
        confirmCallback()
    }
    showConfirm.value = false
}

/**
 * 处理编辑操作
 * @param {Object} user - 用户对象
 */
const handleEdit = (user) => {
    isEditingSelf.value = user.id === currentUser.value?.id
    editForm.value = {
        id: user.id,
        username: user.username,
        level: user.level
    }
    showEditModal.value = true
}

/**
 * 关闭编辑弹窗
 */
const closeEditModal = () => {
    showEditModal.value = false
    isEditingSelf.value = false
    editForm.value = {
        id: null,
        username: '',
        level: 1
    }
}

/**
 * 保存编辑
 */
const saveEdit = async () => {
    if (!editForm.value.id) return
    
    editLoading.value = true
    try {
        const res = await updateUser(editForm.value.id, {
            level: editForm.value.level
        })
        if (res.status === 200 || res.msg === '更新用户信息成功') {
            showToastMessage('success', '更新成功', '用户权限已成功更新')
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

/**
 * 处理删除操作
 * @param {Object} user - 用户对象
 */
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

/**
 * 处理添加用户
 */
const handleAddUser = () => {
    addForm.value = {
        username: '',
        password: '',
        confirm_password: '',
        level: 1
    }
    clearAddFormErrors()
    showAddModal.value = true
}

/**
 * 清空添加表单错误
 */
const clearAddFormErrors = () => {
    addFormErrors.value = {
        username: '',
        password: '',
        confirm_password: ''
    }
}

/**
 * 验证添加表单字段
 * @param {string} field - 字段名
 * @returns {boolean} 是否验证通过
 */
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

/**
 * 验证添加表单
 * @returns {boolean} 是否验证通过
 */
const validateAddForm = () => {
    let isValid = true
    const requiredFields = ['username', 'password', 'confirm_password']
    
    requiredFields.forEach(field => {
        if (!addForm.value[field] || !addForm.value[field].trim()) {
            const messages = {
                username: '用户名不能为空',
                password: '密码不能为空',
                confirm_password: '确认密码不能为空'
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
    
    const mustValidateFields = ['username', 'password']
    mustValidateFields.forEach(field => {
        if (!validateAddField(field)) {
            isValid = false
        }
    })
    
    return isValid
}

/**
 * 关闭添加弹窗
 */
const closeAddModal = () => {
    showAddModal.value = false
    addForm.value = {
        username: '',
        password: '',
        confirm_password: '',
        level: 1
    }
    clearAddFormErrors()
}

/**
 * 保存添加用户
 */
const saveAddUser = async () => {
    if (!validateAddForm()) {
        showToastMessage('warning', '验证失败', '请检查表单中的错误信息')
        return
    }
    
    addLoading.value = true
    try {
        const res = await addUser({
            username: addForm.value.username,
            password: addForm.value.password,
            confirm_password: addForm.value.confirm_password,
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
 * 打开拉入团队弹窗
 */
const openInviteModal = () => {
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
        const inviteRes = await inviteToTeam({
            user_id: targetUser.id,
            level: inviteForm.value.level
        })
        
        if (inviteRes.status === 200) {
            showToastMessage('success', '拉入成功', '用户已成功拉入团队')
            closeInviteModal()
            fetchUserList()
        } else {
            showToastMessage('error', '拉入失败', inviteRes.msg || '请稍后重试')
        }
    } catch (error) {
        console.error('拉入用户失败:', error)
        showToastMessage('error', '拉入失败', '请稍后重试')
    } finally {
        inviteLoading.value = false
    }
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

.role-list-content {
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

.permission-guide {
    display: flex;
    gap: 16px;
    margin-bottom: 20px;
    flex-wrap: wrap;
}

.guide-item {
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 12px 16px;
    background-color: white;
    border-radius: 8px;
    box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
    flex: 1;
    min-width: 280px;
}

.guide-badge {
    padding: 4px 10px;
    border-radius: 12px;
    font-size: 12px;
    font-weight: 500;
    white-space: nowrap;
}

.guide-item.admin .guide-badge {
    background-color: #e8f5e9;
    color: #2e7d32;
}

.guide-item.readonly .guide-badge {
    background-color: #e3f2fd;
    color: #1565c0;
}

.guide-item.none .guide-badge {
    background-color: #ffebee;
    color: #c62828;
}

.guide-desc {
    font-size: 13px;
    color: #666;
    line-height: 1.4;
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

.table-container {
    flex: 1;
    background-color: white;
    border-radius: 8px;
    box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
    overflow: auto;
}

.role-table {
    width: 100%;
    border-collapse: collapse;
}

.role-table thead th {
    background-color: #f8f9fa;
    padding: 15px 12px;
    text-align: left;
    font-size: 14px;
    font-weight: 600;
    color: #333;
    border-bottom: 2px solid #e0e0e0;
}

.role-table tbody tr {
    height: 50px;
}

.role-table tbody td {
    padding: 14px 12px;
    font-size: 14px;
    color: #555;
    border-bottom: 1px solid #f0f0f0;
    height: 50px;
}

.role-table tbody tr:hover {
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

.level-badge {
    display: inline-block;
    padding: 4px 12px;
    border-radius: 12px;
    font-size: 12px;
    font-weight: 500;
}

.level-admin {
    background-color: #e8f5e9;
    color: #2e7d32;
}

.level-readonly {
    background-color: #e3f2fd;
    color: #1565c0;
}

.level-none {
    background-color: #ffebee;
    color: #c62828;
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
    background: rgba(15, 23, 42, 0.6);
    backdrop-filter: blur(8px);
    display: flex;
    justify-content: center;
    align-items: center;
    z-index: 1000;
}

.modal-content {
    background: linear-gradient(180deg, #ffffff 0%, #fafbfc 100%);
    border-radius: 20px;
    width: 450px;
    max-width: 90%;
    box-shadow: 
        0 25px 50px -12px rgba(0, 0, 0, 0.25),
        0 0 0 1px rgba(255, 255, 255, 0.1) inset;
    overflow: hidden;
    transform-origin: center;
}

.modal-content.add-modal {
    width: 500px;
}

.invite-modal {
    width: 480px;
}

.modal-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 24px 28px;
    background: linear-gradient(135deg, rgba(102, 126, 234, 0.05) 0%, rgba(118, 75, 162, 0.05) 100%);
    border-bottom: 1px solid rgba(102, 126, 234, 0.1);
}

.modal-header h3 {
    font-size: 18px;
    font-weight: 600;
    color: #1a1a2e;
    margin: 0;
    display: flex;
    align-items: center;
    gap: 10px;
}

.modal-header h3::before {
    content: '';
    width: 4px;
    height: 20px;
    background: linear-gradient(180deg, #667eea 0%, #764ba2 100%);
    border-radius: 2px;
}

.modal-close {
    background: rgba(0, 0, 0, 0.04);
    border: none;
    padding: 8px;
    cursor: pointer;
    color: #8c8c8c;
    border-radius: 10px;
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 20px;
    line-height: 1;
}

.modal-close:hover {
    background: rgba(255, 107, 107, 0.1);
    color: #ff6b6b;
    transform: rotate(90deg);
}

.modal-body {
    padding: 28px;
}

.form-group {
    margin-bottom: 24px;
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
    margin-bottom: 24px;
}

.form-row .form-group {
    margin-bottom: 0;
}

.form-group label {
    display: flex;
    align-items: center;
    font-size: 14px;
    font-weight: 600;
    color: #374151;
    margin-bottom: 10px;
}

.form-group label .required {
    color: #ff6b6b;
    margin-left: 2px;
}

.field-hint {
    font-size: 12px;
    color: #6b7280;
    font-weight: normal;
    margin-left: 4px;
    display: block;
    margin-top: 8px;
    line-height: 1.5;
}

.form-input {
    width: 100%;
    padding: 14px 16px;
    border: 2px solid #e5e7eb;
    border-radius: 12px;
    font-size: 14px;
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    background: #fff;
}

.form-input::placeholder {
    color: #9ca3af;
}

.form-input:hover {
    border-color: #d1d5db;
}

.form-input:focus {
    outline: none;
    border-color: #667eea;
    box-shadow: 
        0 0 0 4px rgba(102, 126, 234, 0.1),
        0 2px 8px rgba(102, 126, 234, 0.1);
}

.form-input.input-error {
    border-color: #ff6b6b;
    background: linear-gradient(135deg, #fff5f5 0%, #fff 100%);
    animation: shake 0.4s ease-in-out;
}

@keyframes shake {
    0%, 100% { transform: translateX(0); }
    25% { transform: translateX(-4px); }
    75% { transform: translateX(4px); }
}

.form-input.input-error:focus {
    box-shadow: 0 0 0 4px rgba(255, 107, 107, 0.1);
}

.readonly-field {
    background-color: #f5f7fa;
    color: #606266;
    cursor: not-allowed;
    min-height: 48px;
    display: flex;
    align-items: center;
    border-color: #e5e7eb;
}

.error-message {
    display: flex;
    align-items: center;
    gap: 6px;
    color: #ff6b6b;
    font-size: 12px;
    margin-top: 8px;
    padding-left: 4px;
}

.error-message::before {
    content: '!';
    width: 16px;
    height: 16px;
    background: rgba(255, 107, 107, 0.1);
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 10px;
    font-weight: bold;
}

.required {
    color: #ff6b6b;
    margin-left: 2px;
}

.modal-footer {
    display: flex;
    justify-content: flex-end;
    gap: 12px;
    padding: 20px 28px;
    border-top: 1px solid #f0f0f0;
    background: linear-gradient(180deg, #fafbfc 0%, #f5f7fa 100%);
}

.btn-cancel {
    padding: 12px 28px;
    background: linear-gradient(135deg, #ffffff 0%, #f8f9fa 100%);
    border: 2px solid #e0e0e0;
    border-radius: 12px;
    font-size: 14px;
    font-weight: 600;
    color: #666;
    cursor: pointer;
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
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
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    border: none;
    border-radius: 12px;
    font-size: 14px;
    font-weight: 600;
    color: white;
    cursor: pointer;
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    box-shadow: 0 4px 14px rgba(102, 126, 234, 0.35);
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
    background: linear-gradient(135deg, #764ba2 0%, #667eea 100%);
    transform: translateY(-2px);
    box-shadow: 0 6px 20px rgba(102, 126, 234, 0.45);
}

.btn-save:hover:not(:disabled)::before {
    left: 100%;
}

.btn-save:active:not(:disabled) {
    transform: translateY(0);
}

.btn-save:disabled {
    opacity: 0.6;
    cursor: not-allowed;
    transform: none;
    box-shadow: none;
}

.custom-toast {
    position: fixed;
    top: 24px;
    right: 24px;
    min-width: 360px;
    max-width: 460px;
    background: linear-gradient(180deg, #ffffff 0%, #fafbfc 100%);
    border-radius: 16px;
    box-shadow: 
        0 10px 40px rgba(0, 0, 0, 0.12),
        0 0 0 1px rgba(0, 0, 0, 0.03);
    padding: 18px 22px 22px 22px;
    display: flex;
    align-items: flex-start;
    gap: 16px;
    z-index: 9999;
    overflow: hidden;
}

.custom-toast.success {
    border-left: 5px solid #52c41a;
}

.custom-toast.success::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    height: 2px;
    background: linear-gradient(90deg, #52c41a 0%, #389e0d 100%);
}

.custom-toast.error {
    border-left: 5px solid #ff6b6b;
}

.custom-toast.error::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    height: 2px;
    background: linear-gradient(90deg, #ff6b6b 0%, #ee5a5a 100%);
}

.custom-toast.warning {
    border-left: 5px solid #faad14;
}

.custom-toast.warning::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    height: 2px;
    background: linear-gradient(90deg, #faad14 0%, #d48806 100%);
}

.toast-icon {
    flex-shrink: 0;
}

.success-icon,
.error-icon,
.warning-icon {
    width: 42px;
    height: 42px;
    border-radius: 12px;
    display: flex;
    align-items: center;
    justify-content: center;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.success-icon {
    background: linear-gradient(135deg, #52c41a 0%, #389e0d 100%);
    color: white;
}

.success-icon svg {
    width: 20px;
    height: 20px;
}

.error-icon {
    background: linear-gradient(135deg, #ff6b6b 0%, #ee5a5a 100%);
    color: white;
}

.error-icon svg {
    width: 20px;
    height: 20px;
}

.warning-icon {
    background: linear-gradient(135deg, #faad14 0%, #d48806 100%);
    color: white;
}

.warning-icon svg {
    width: 20px;
    height: 20px;
}

.toast-content {
    flex: 1;
    min-width: 0;
    padding-top: 2px;
}

.toast-title {
    font-size: 15px;
    font-weight: 700;
    color: #1a1a2e;
    margin-bottom: 4px;
    letter-spacing: -0.2px;
}

.toast-message {
    font-size: 13px;
    color: #6b7280;
    line-height: 1.6;
}

.toast-close {
    flex-shrink: 0;
    width: 28px;
    height: 28px;
    border: none;
    background: rgba(0, 0, 0, 0.04);
    color: #9ca3af;
    cursor: pointer;
    border-radius: 8px;
    display: flex;
    align-items: center;
    justify-content: center;
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    margin-top: -2px;
    font-size: 14px;
}

.toast-close:hover {
    background: rgba(0, 0, 0, 0.08);
    color: #6b7280;
    transform: rotate(90deg);
}

.toast-progress {
    position: absolute;
    bottom: 0;
    left: 0;
    right: 0;
    height: 4px;
    background: rgba(0, 0, 0, 0.05);
    border-radius: 0 0 16px 16px;
    overflow: hidden;
}

.progress-bar {
    position: absolute;
    top: 0;
    left: 0;
    height: 100%;
    width: 100%;
    transform-origin: left center;
    animation: progressShrink linear forwards;
}

.custom-toast.success .progress-bar {
    background: linear-gradient(90deg, #52c41a 0%, #95de64 100%);
    box-shadow: 0 0 8px rgba(82, 196, 26, 0.5);
}

.custom-toast.error .progress-bar {
    background: linear-gradient(90deg, #ff6b6b 0%, #ff9c9c 100%);
    box-shadow: 0 0 8px rgba(255, 107, 107, 0.5);
}

.custom-toast.warning .progress-bar {
    background: linear-gradient(90deg, #faad14 0%, #ffc53d 100%);
    box-shadow: 0 0 8px rgba(250, 173, 20, 0.5);
}

@keyframes progressShrink {
    from {
        transform: scaleX(1);
    }
    to {
        transform: scaleX(0);
    }
}

.toast-enter-active {
    animation: toastIn 0.5s cubic-bezier(0.34, 1.56, 0.64, 1);
}

.toast-leave-active {
    animation: toastOut 0.35s cubic-bezier(0.4, 0, 1, 1);
}

@keyframes toastIn {
    0% {
        opacity: 0;
        transform: translateX(100%) scale(0.8) rotate(-5deg);
    }
    60% {
        transform: translateX(-10px) scale(1.02) rotate(1deg);
    }
    100% {
        opacity: 1;
        transform: translateX(0) scale(1) rotate(0);
    }
}

@keyframes toastOut {
    0% {
        opacity: 1;
        transform: translateX(0) scale(1);
    }
    100% {
        opacity: 0;
        transform: translateX(100%) scale(0.9);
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
    z-index: 1001;
}

.confirm-modal {
    background: linear-gradient(180deg, #ffffff 0%, #fafbfc 100%);
    border-radius: 24px;
    padding: 40px 36px;
    max-width: 420px;
    width: 90%;
    text-align: center;
    box-shadow: 
        0 25px 50px -12px rgba(0, 0, 0, 0.25),
        0 0 0 1px rgba(255, 255, 255, 0.1) inset;
    position: relative;
    overflow: hidden;
}

.confirm-modal::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    height: 4px;
    background: linear-gradient(90deg, #ff6b6b 0%, #ee5a5a 50%, #ff6b6b 100%);
    background-size: 200% 100%;
    animation: gradientMove 2s ease infinite;
}

@keyframes gradientMove {
    0% { background-position: 0% 0%; }
    50% { background-position: 100% 0%; }
    100% { background-position: 0% 0%; }
}

.confirm-icon-wrapper {
    margin-bottom: 24px;
}

.confirm-icon {
    width: 80px;
    height: 80px;
    margin: 0 auto;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
}

.confirm-icon.danger {
    background: linear-gradient(135deg, #fff2f0 0%, #ffebe8 100%);
    box-shadow: 
        0 8px 24px rgba(255, 107, 107, 0.2),
        inset 0 2px 4px rgba(255, 255, 255, 0.8);
    animation: dangerPulse 1.5s ease-in-out infinite;
}

.confirm-icon.danger svg {
    width: 32px;
    height: 32px;
    color: #ff6b6b;
    filter: drop-shadow(0 2px 4px rgba(255, 107, 107, 0.3));
}

.confirm-icon.info {
    background: linear-gradient(135deg, #eff6ff 0%, #dbeafe 100%);
    box-shadow: 
        0 8px 24px rgba(59, 130, 246, 0.2),
        inset 0 2px 4px rgba(255, 255, 255, 0.8);
    animation: infoPulse 1.5s ease-in-out infinite;
}

.confirm-icon.info svg {
    width: 32px;
    height: 32px;
    color: #3b82f6;
    filter: drop-shadow(0 2px 4px rgba(59, 130, 246, 0.3));
}

@keyframes dangerPulse {
    0%, 100% { 
        box-shadow: 
            0 8px 24px rgba(255, 107, 107, 0.2),
            inset 0 2px 4px rgba(255, 255, 255, 0.8),
            0 0 0 0 rgba(255, 107, 107, 0.4); 
    }
    50% { 
        box-shadow: 
            0 8px 24px rgba(255, 107, 107, 0.2),
            inset 0 2px 4px rgba(255, 255, 255, 0.8),
            0 0 0 16px rgba(255, 107, 107, 0); 
    }
}

@keyframes infoPulse {
    0%, 100% { 
        box-shadow: 
            0 8px 24px rgba(59, 130, 246, 0.2),
            inset 0 2px 4px rgba(255, 255, 255, 0.8),
            0 0 0 0 rgba(59, 130, 246, 0.4); 
    }
    50% { 
        box-shadow: 
            0 8px 24px rgba(59, 130, 246, 0.2),
            inset 0 2px 4px rgba(255, 255, 255, 0.8),
            0 0 0 16px rgba(59, 130, 246, 0); 
    }
}

.confirm-title {
    font-size: 22px;
    font-weight: 700;
    color: #1a1a2e;
    margin-bottom: 12px;
    letter-spacing: -0.3px;
}

.confirm-message {
    font-size: 14px;
    color: #6b7280;
    line-height: 1.7;
    margin-bottom: 32px;
    padding: 0 8px;
}

.confirm-buttons {
    display: flex;
    gap: 16px;
    justify-content: center;
}

.confirm-btn {
    padding: 14px 32px;
    border-radius: 14px;
    font-size: 14px;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    border: none;
    min-width: 120px;
}

.confirm-btn.cancel {
    background: #f5f5f5;
    color: #6b7280;
    border: 2px solid transparent;
}

.confirm-btn.cancel:hover {
    background: #ebebeb;
    color: #374151;
    transform: translateY(-2px);
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
}

.confirm-btn.confirm {
    color: white;
}

.confirm-btn.confirm.danger {
    background: linear-gradient(135deg, #ff6b6b 0%, #ee5a5a 100%);
    box-shadow: 0 4px 14px rgba(255, 107, 107, 0.35);
}

.confirm-btn.confirm.danger:hover {
    transform: translateY(-2px);
    box-shadow: 0 6px 20px rgba(255, 107, 107, 0.45);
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
    animation: confirmIn 0.4s cubic-bezier(0.34, 1.56, 0.64, 1);
}

.confirm-leave-active {
    animation: confirmOut 0.3s cubic-bezier(0.4, 0, 1, 1);
}

@keyframes confirmIn {
    from {
        opacity: 0;
    }
    to {
        opacity: 1;
    }
}

@keyframes confirmOut {
    from {
        opacity: 1;
    }
    to {
        opacity: 0;
    }
}

.confirm-enter-from .confirm-modal,
.confirm-leave-to .confirm-modal {
    animation: confirmModalOut 0.3s cubic-bezier(0.4, 0, 1, 1) forwards;
}

.confirm-enter-active .confirm-modal {
    animation: confirmModalIn 0.4s cubic-bezier(0.34, 1.56, 0.64, 1);
}

@keyframes confirmModalIn {
    from {
        opacity: 0;
        transform: scale(0.85);
    }
    to {
        opacity: 1;
        transform: scale(1);
    }
}

@keyframes confirmModalOut {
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
    
    .permission-guide {
        flex-direction: column;
    }
    
    .guide-item {
        min-width: 100%;
    }
    
    .role-table thead th,
    .role-table tbody td {
        padding: 10px 8px;
        font-size: 12px;
    }
    
    .pagination {
        flex-direction: column;
        gap: 15px;
    }
}
</style>
