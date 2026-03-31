<template>
    <div class="my-info-content">
        <div class="content-body">
            <div class="page-header">
                <h3>个人信息</h3>
            </div>

            <div class="info-container" v-if="!loading">
                <div class="info-card avatar-card">
                    <div class="card-header">
                        <span class="card-icon">🖼️</span>
                        <h4>头像设置</h4>
                    </div>
                    <div class="card-body">
                        <div class="avatar-preview-section">
                            <div class="current-avatar">
                                <img v-if="userInfo.avatar" :src="userInfo.avatar" alt="当前头像" class="avatar-img">
                                <div v-else class="avatar-placeholder">
                                    {{ avatarPlaceholder }}
                                </div>
                            </div>
                            <div class="avatar-info">
                                <h5>当前头像</h5>
                                <p>点击下方头像或上传图片更换</p>
                            </div>
                        </div>
                        
                        <div class="avatar-selection">
                            <h5 class="section-title">系统默认头像</h5>
                            <div class="default-avatars">
                                <div 
                                    v-for="(avatar, index) in defaultAvatars" 
                                    :key="index"
                                    class="avatar-option"
                                    :class="{ active: userInfo.avatar === avatar.url }"
                                    @click="selectDefaultAvatar(avatar.url)"
                                >
                                    <img :src="avatar.url" :alt="avatar.name" class="avatar-thumb">
                                    <span class="avatar-name">{{ avatar.name }}</span>
                                </div>
                            </div>
                        </div>
                        
                        <div class="avatar-upload">
                            <h5 class="section-title">自定义头像</h5>
                            <div class="upload-area" @click="triggerUpload" @dragover.prevent @drop.prevent="handleDrop">
                                <input 
                                    type="file" 
                                    ref="fileInput"
                                    accept="image/jpeg,image/jpg,image/png,image/gif,image/webp"
                                    @change="handleFileChange"
                                    style="display: none"
                                >
                                <div class="upload-icon">📤</div>
                                <p class="upload-text">点击或拖拽图片到此处上传</p>
                                <p class="upload-hint">支持 JPG、PNG、GIF、WebP 等格式，图片将自动压缩优化</p>
                            </div>
                            <div v-if="uploadPreview" class="upload-preview">
                                <img :src="uploadPreview" alt="预览" class="preview-img">
                                <div class="preview-actions">
                                    <button class="confirm-upload-btn" @click="confirmUpload" :disabled="uploadLoading">
                                        {{ uploadLoading ? '上传中...' : '确认使用' }}
                                    </button>
                                    <button class="cancel-upload-btn" @click="cancelUpload">取消</button>
                                </div>
                            </div>
                        </div>
                    </div>
                </div>

                <div class="info-card">
                    <div class="card-header">
                        <span class="card-icon">👤</span>
                        <h4>基本信息</h4>
                    </div>
                    <div class="card-body">
                        <div class="info-row">
                            <label class="info-label">用户ID</label>
                            <div class="info-value readonly">{{ userInfo.id }}</div>
                        </div>
                        <div class="info-row">
                            <label class="info-label">用户名</label>
                            <div class="info-value" :class="{ restricted: !canChangeUsername }">
                                <div class="value-with-status">
                                    <span>{{ userInfo.username }}</span>
                                    <span class="status-tag" :class="canChangeUsername ? 'can-change' : 'restricted'">
                                        {{ canChangeUsername ? '可修改' : '限制中' }}
                                    </span>
                                </div>
                                <div class="change-info" v-if="userInfo.username_changed_at">
                                    <small>上次修改: {{ formatDate(userInfo.username_changed_at) }}</small>
                                    <small v-if="!canChangeUsername">剩余: {{ usernameRemainingDays }}天</small>
                                </div>
                                <button class="change-btn" @click="openUsernameModal" :disabled="!canChangeUsername">
                                    修改用户名
                                </button>
                            </div>
                        </div>
                        <div class="info-row">
                            <label class="info-label">昵称</label>
                            <div class="info-value">
                                <span v-if="!editing.nick_name">{{ userInfo.nick_name || '未设置' }}</span>
                                <input 
                                    v-else
                                    type="text" 
                                    v-model="editForm.nick_name" 
                                    class="edit-input"
                                    placeholder="请输入昵称"
                                >
                                <div class="edit-actions" v-if="!editing.nick_name">
                                    <button class="edit-btn" @click="startEdit('nick_name')">修改</button>
                                </div>
                                <div class="edit-actions" v-else>
                                    <button class="save-btn" @click="saveField('nick_name')" :disabled="saveLoading">保存</button>
                                    <button class="cancel-btn" @click="cancelEdit('nick_name')">取消</button>
                                </div>
                            </div>
                        </div>
                        <div class="info-row">
                            <label class="info-label">权限等级</label>
                            <div class="info-value readonly">
                                <span class="level-badge" :class="userInfo.level === 0 ? 'admin' : 'readonly'">
                                    {{ userInfo.level === 0 ? '超级管理员' : '只读用户' }}
                                </span>
                            </div>
                        </div>
                    </div>
                </div>

                <div class="info-card">
                    <div class="card-header">
                        <span class="card-icon">📞</span>
                        <h4>联系方式</h4>
                    </div>
                    <div class="card-body">
                        <div class="info-row">
                            <label class="info-label">手机号</label>
                            <div class="info-value">
                                <span v-if="!editing.phone">{{ userInfo.phone }}</span>
                                <input 
                                    v-else
                                    type="text" 
                                    v-model="editForm.phone" 
                                    class="edit-input"
                                    placeholder="请输入手机号"
                                    maxlength="11"
                                >
                                <div class="edit-actions" v-if="!editing.phone">
                                    <button class="edit-btn" @click="startEdit('phone')">修改</button>
                                </div>
                                <div class="edit-actions" v-else>
                                    <button class="save-btn" @click="saveField('phone')" :disabled="saveLoading">保存</button>
                                    <button class="cancel-btn" @click="cancelEdit('phone')">取消</button>
                                </div>
                            </div>
                        </div>
                        <div class="info-row">
                            <label class="info-label">邮箱</label>
                            <div class="info-value">
                                <span v-if="!editing.email">{{ userInfo.email }}</span>
                                <input 
                                    v-else
                                    type="email" 
                                    v-model="editForm.email" 
                                    class="edit-input"
                                    placeholder="请输入邮箱"
                                >
                                <div class="edit-actions" v-if="!editing.email">
                                    <button class="edit-btn" @click="startEdit('email')">修改</button>
                                </div>
                                <div class="edit-actions" v-else>
                                    <button class="save-btn" @click="saveField('email')" :disabled="saveLoading">保存</button>
                                    <button class="cancel-btn" @click="cancelEdit('email')">取消</button>
                                </div>
                            </div>
                        </div>
                    </div>
                </div>

                <div class="info-card">
                    <div class="card-header">
                        <span class="card-icon">🔐</span>
                        <h4>安全设置</h4>
                    </div>
                    <div class="card-body">
                        <div class="info-row">
                            <label class="info-label">密码</label>
                            <div class="info-value">
                                <div class="value-with-status">
                                    <span>••••••••</span>
                                    <span class="status-tag" :class="canChangePassword ? 'can-change' : 'restricted'">
                                        {{ canChangePassword ? '可修改' : '限制中' }}
                                    </span>
                                    <span class="status-tag" :class="canResetPassword ? 'can-change' : 'restricted'">
                                        {{ canResetPassword ? '可重置' : '冷却中' }}
                                    </span>
                                </div>
                                <div class="change-info">
                                    <small v-if="userInfo.password_changed_at">上次修改: {{ formatDate(userInfo.password_changed_at) }}</small>
                                    <small v-if="!canChangePassword && passwordRemainingDays > 0">修改剩余: {{ passwordRemainingDays }}天</small>
                                    <small v-if="userInfo.reset_password_at">上次重置: {{ formatDate(userInfo.reset_password_at) }}</small>
                                    <small v-if="!canResetPassword && resetPasswordRemainingDays > 0">重置剩余: {{ resetPasswordRemainingDays }}天</small>
                                </div>
                                <button class="change-btn" @click="openPasswordModal" :disabled="!canChangePassword">
                                    修改密码
                                </button>
                                <button class="reset-btn" @click="handleResetPassword" :disabled="resetLoading || !canResetPassword">
                                    {{ resetLoading ? '重置中...' : '重置密码' }}
                                </button>
                            </div>
                        </div>
                    </div>
                </div>
            </div>

            <div class="loading-container" v-else>
                <div class="loading-spinner"></div>
                <p>加载中...</p>
            </div>
        </div>

        <div v-if="showPasswordModal" class="modal-overlay" @click.self="closePasswordModal">
            <div class="modal-content">
                <div class="modal-header">
                    <h3>修改密码</h3>
                    <button class="modal-close" @click="closePasswordModal">&times;</button>
                </div>
                <div class="modal-body">
                    <div class="form-group">
                        <label>原密码 <span class="required">*</span></label>
                        <input 
                            type="password" 
                            v-model="passwordForm.old_password" 
                            placeholder="请输入原密码"
                            class="form-input"
                        >
                    </div>
                    <div class="form-group">
                        <label>新密码 <span class="required">*</span></label>
                        <input 
                            type="password" 
                            v-model="passwordForm.new_password" 
                            placeholder="请输入新密码(至少6位)"
                            class="form-input"
                        >
                    </div>
                    <div class="form-group">
                        <label>确认新密码 <span class="required">*</span></label>
                        <input 
                            type="password" 
                            v-model="passwordForm.confirm_password" 
                            placeholder="请再次输入新密码"
                            class="form-input"
                        >
                    </div>
                    <div class="form-tip">
                        <p>注意：密码修改成功后，7天内无法再次修改</p>
                        <p>提示：忘记密码时可使用重置密码功能，重置后可立即修改密码</p>
                    </div>
                </div>
                <div class="modal-footer">
                    <button class="btn-cancel" @click="closePasswordModal">取消</button>
                    <button class="btn-save" @click="changePassword" :disabled="modalLoading">
                        {{ modalLoading ? '修改中...' : '确认修改' }}
                    </button>
                </div>
            </div>
        </div>

        <div v-if="showUsernameModal" class="modal-overlay" @click.self="closeUsernameModal">
            <div class="modal-content">
                <div class="modal-header">
                    <h3>修改用户名</h3>
                    <button class="modal-close" @click="closeUsernameModal">&times;</button>
                </div>
                <div class="modal-body">
                    <div class="form-group">
                        <label>当前用户名</label>
                        <input 
                            type="text" 
                            :value="userInfo.username" 
                            class="form-input"
                            disabled
                        >
                    </div>
                    <div class="form-group">
                        <label>新用户名 <span class="required">*</span></label>
                        <input 
                            type="text" 
                            v-model="usernameForm.new_username" 
                            placeholder="请输入新用户名(3-20位)"
                            class="form-input"
                            maxlength="20"
                        >
                    </div>
                    <div class="form-tip">
                        <p>用户名要求：3-20位，只能包含字母、数字、下划线和中文</p>
                        <p>注意：用户名修改成功后，半年内无法再次修改</p>
                    </div>
                </div>
                <div class="modal-footer">
                    <button class="btn-cancel" @click="closeUsernameModal">取消</button>
                    <button class="btn-save" @click="changeUsername" :disabled="modalLoading">
                        {{ modalLoading ? '修改中...' : '确认修改' }}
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
    </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import { useStore } from 'vuex'
import { getMyInfo, updateMyInfo, resPassword } from '../api/index'

const router = useRouter()
const store = useStore()

const loading = ref(false)
const saveLoading = ref(false)
const modalLoading = ref(false)
const uploadLoading = ref(false)
const resetLoading = ref(false)
const fileInput = ref(null)
const uploadPreview = ref(null)
const selectedFile = ref(null)

const userInfo = ref({
    id: null,
    username: '',
    nick_name: '',
    phone: '',
    email: '',
    level: 1,
    avatar: '',
    password_changed_at: null,
    username_changed_at: null,
    reset_password_at: null
})

const editing = ref({
    nick_name: false,
    phone: false,
    email: false
})

const editForm = ref({
    nick_name: '',
    phone: '',
    email: ''
})

const showPasswordModal = ref(false)
const passwordForm = ref({
    old_password: '',
    new_password: '',
    confirm_password: ''
})

const showUsernameModal = ref(false)
const usernameForm = ref({
    new_username: ''
})

const showToast = ref(false)
const toastType = ref('success')
const toastTitle = ref('')
const toastMessage = ref('')
const toastDuration = ref(3000)
const toastKey = ref(0)
let toastTimer = null

/**
 * 系统默认头像列表
 */
const defaultAvatars = ref([
    { name: '蓝色渐变', url: 'data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIxMDAiIGhlaWdodD0iMTAwIiB2aWV3Qm94PSIwIDAgMTAwIDEwMCI+PGRlZnM+PGxpbmVhckdyYWRpZW50IGlkPSJnMSIgeDE9IjAlIiB5MT0iMCUiIHgyPSIxMDAlIiB5Mj0iMTAwJSI+PHN0b3Agb2Zmc2V0PSIwJSIgc3R5bGU9InN0b3AtY29sb3I6IzY2N2VlYSIvPjxzdG9wIG9mZnNldD0iMTAwJSIgc3R5bGU9InN0b3AtY29sb3I6Izc2NGJhMiIvPjwvbGluZWFyR3JhZGllbnQ+PC9kZWZzPjxjaXJjbGUgY3g9IjUwIiBjeT0iNTAiIHI9IjUwIiBmaWxsPSJ1cmwoI2cxKSIvPjx0ZXh0IHg9IjUwIiB5PSI2NSIgZm9udC1zaXplPSI0MCIgZmlsbD0id2hpdGUiIHRleHQtYW5jaG9yPSJtaWRkbGUiIGZvbnQtZmFtaWx5PSJBcmlhbCI+QTwvdGV4dD48L3N2Zz4=' },
    { name: '绿色渐变', url: 'data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIxMDAiIGhlaWdodD0iMTAwIiB2aWV3Qm94PSIwIDAgMTAwIDEwMCI+PGRlZnM+PGxpbmVhckdyYWRpZW50IGlkPSJnMSIgeDE9IjAlIiB5MT0iMCUiIHgyPSIxMDAlIiB5Mj0iMTAwJSI+PHN0b3Agb2Zmc2V0PSIwJSIgc3R5bGU9InN0b3AtY29sb3I6IzQzZTk3YiIvPjxzdG9wIG9mZnNldD0iMTAwJSIgc3R5bGU9InN0b3AtY29sb3I6IzM4ZjlkNyIvPjwvbGluZWFyR3JhZGllbnQ+PC9kZWZzPjxjaXJjbGUgY3g9IjUwIiBjeT0iNTAiIHI9IjUwIiBmaWxsPSJ1cmwoI2cxKSIvPjx0ZXh0IHg9IjUwIiB5PSI2NSIgZm9udC1zaXplPSI0MCIgZmlsbD0id2hpdGUiIHRleHQtYW5jaG9yPSJtaWRkbGUiIGZvbnQtZmFtaWx5PSJBcmlhbCI+QjwvdGV4dD48L3N2Zz4=' },
    { name: '橙色渐变', url: 'data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIxMDAiIGhlaWdodD0iMTAwIiB2aWV3Qm94PSIwIDAgMTAwIDEwMCI+PGRlZnM+PGxpbmVhckdyYWRpZW50IGlkPSJnMSIgeDE9IjAlIiB5MT0iMCUiIHgyPSIxMDAlIiB5Mj0iMTAwJSI+PHN0b3Agb2Zmc2V0PSIwJSIgc3R5bGU9InN0b3AtY29sb3I6I2ZhNzA5YSIvPjxzdG9wIG9mZnNldD0iMTAwJSIgc3R5bGU9InN0b3AtY29sb3I6I2ZlZTE0MCIvPjwvbGluZWFyR3JhZGllbnQ+PC9kZWZzPjxjaXJjbGUgY3g9IjUwIiBjeT0iNTAiIHI9IjUwIiBmaWxsPSJ1cmwoI2cxKSIvPjx0ZXh0IHg9IjUwIiB5PSI2NSIgZm9udC1zaXplPSI0MCIgZmlsbD0id2hpdGUiIHRleHQtYW5jaG9yPSJtaWRkbGUiIGZvbnQtZmFtaWx5PSJBcmlhbCI+QzwvdGV4dD48L3N2Zz4=' },
    { name: '粉色渐变', url: 'data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIxMDAiIGhlaWdodD0iMTAwIiB2aWV3Qm94PSIwIDAgMTAwIDEwMCI+PGRlZnM+PGxpbmVhckdyYWRpZW50IGlkPSJnMSIgeDE9IjAlIiB5MT0iMCUiIHgyPSIxMDAlIiB5Mj0iMTAwJSI+PHN0b3Agb2Zmc2V0PSIwJSIgc3R5bGU9InN0b3AtY29sb3I6I2YwOTNmYiIvPjxzdG9wIG9mZnNldD0iMTAwJSIgc3R5bGU9InN0b3AtY29sb3I6I2Y1NTc2YyIvPjwvbGluZWFyR3JhZGllbnQ+PC9kZWZzPjxjaXJjbGUgY3g9IjUwIiBjeT0iNTAiIHI9IjUwIiBmaWxsPSJ1cmwoI2cxKSIvPjx0ZXh0IHg9IjUwIiB5PSI2NSIgZm9udC1zaXplPSI0MCIgZmlsbD0id2hpdGUiIHRleHQtYW5jaG9yPSJtaWRkbGUiIGZvbnQtZmFtaWx5PSJBcmlhbCI+RDwvdGV4dD48L3N2Zz4=' },
    { name: '青色渐变', url: 'data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIxMDAiIGhlaWdodD0iMTAwIiB2aWV3Qm94PSIwIDAgMTAwIDEwMCI+PGRlZnM+PGxpbmVhckdyYWRpZW50IGlkPSJnMSIgeDE9IjAlIiB5MT0iMCUiIHgyPSIxMDAlIiB5Mj0iMTAwJSI+PHN0b3Agb2Zmc2V0PSIwJSIgc3R5bGU9InN0b3AtY29sb3I6IzRmYWNmZSIvPjxzdG9wIG9mZnNldD0iMTAwJSIgc3R5bGU9InN0b3AtY29sb3I6IzAwZjJmZSIvPjwvbGluZWFyR3JhZGllbnQ+PC9kZWZzPjxjaXJjbGUgY3g9IjUwIiBjeT0iNTAiIHI9IjUwIiBmaWxsPSJ1cmwoI2cxKSIvPjx0ZXh0IHg9IjUwIiB5PSI2NSIgZm9udC1zaXplPSI0MCIgZmlsbD0id2hpdGUiIHRleHQtYW5jaG9yPSJtaWRkbGUiIGZvbnQtZmFtaWx5PSJBcmlhbCI+RTwvdGV4dD48L3N2Zz4=' },
    { name: '紫色渐变', url: 'data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIxMDAiIGhlaWdodD0iMTAwIiB2aWV3Qm94PSIwIDAgMTAwIDEwMCI+PGRlZnM+PGxpbmVhckdyYWRpZW50IGlkPSJnMSIgeDE9IjAlIiB5MT0iMCUiIHgyPSIxMDAlIiB5Mj0iMTAwJSI+PHN0b3Agb2Zmc2V0PSIwJSIgc3R5bGU9InN0b3AtY29sb3I6I2E4NThmYSIvPjxzdG9wIG9mZnNldD0iMTAwJSIgc3R5bGU9InN0b3AtY29sb3I6IzZmNDJjZSIvPjwvbGluZWFyR3JhZGllbnQ+PC9kZWZzPjxjaXJjbGUgY3g9IjUwIiBjeT0iNTAiIHI9IjUwIiBmaWxsPSJ1cmwoI2cxKSIvPjx0ZXh0IHg9IjUwIiB5PSI2NSIgZm9udC1zaXplPSI0MCIgZmlsbD0id2hpdGUiIHRleHQtYW5jaG9yPSJtaWRkbGUiIGZvbnQtZmFtaWx5PSJBcmlhbCI+RjwvdGV4dD48L3N2Zz4=' }
])

/**
 * 生成头像占位符文字（取用户名首字符）
 * @returns {string} - 占位符文字
 */
const avatarPlaceholder = computed(() => {
    const username = userInfo.value?.username || userInfo.value?.nick_name || '用户'
    return username.charAt(0).toUpperCase()
})

const canChangePassword = computed(() => {
    if (!userInfo.value.password_changed_at) return true
    const lastChange = new Date(userInfo.value.password_changed_at)
    const now = new Date()
    const diffDays = Math.floor((now - lastChange) / (1000 * 60 * 60 * 24))
    return diffDays >= 7
})

const canChangeUsername = computed(() => {
    if (!userInfo.value.username_changed_at) return true
    const lastChange = new Date(userInfo.value.username_changed_at)
    const now = new Date()
    const diffDays = Math.floor((now - lastChange) / (1000 * 60 * 60 * 24))
    return diffDays >= 180
})

const passwordRemainingDays = computed(() => {
    if (!userInfo.value.password_changed_at) return 0
    const lastChange = new Date(userInfo.value.password_changed_at)
    const now = new Date()
    const diffDays = Math.floor((now - lastChange) / (1000 * 60 * 60 * 24))
    return Math.max(0, 7 - diffDays)
})

const canResetPassword = computed(() => {
    if (!userInfo.value.reset_password_at) return true
    const lastReset = new Date(userInfo.value.reset_password_at)
    const now = new Date()
    const diffDays = Math.floor((now - lastReset) / (1000 * 60 * 60 * 24))
    return diffDays >= 7
})

const resetPasswordRemainingDays = computed(() => {
    if (!userInfo.value.reset_password_at) return 0
    const lastReset = new Date(userInfo.value.reset_password_at)
    const now = new Date()
    const diffDays = Math.floor((now - lastReset) / (1000 * 60 * 60 * 24))
    return Math.max(0, 7 - diffDays)
})

const usernameRemainingDays = computed(() => {
    if (!userInfo.value.username_changed_at) return 0
    const lastChange = new Date(userInfo.value.username_changed_at)
    const now = new Date()
    const diffDays = Math.floor((now - lastChange) / (1000 * 60 * 60 * 24))
    return Math.max(0, 180 - diffDays)
})

const fetchUserInfo = async () => {
    loading.value = true
    try {
        const res = await getMyInfo()
        if (res.data) {
            userInfo.value = res.data
        }
    } catch (error) {
        console.error('获取用户信息失败:', error)
        showToastMessage('error', '获取失败', '无法获取用户信息')
    } finally {
        loading.value = false
    }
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

const startEdit = (field) => {
    editing.value[field] = true
    editForm.value[field] = userInfo.value[field] || ''
}

const cancelEdit = (field) => {
    editing.value[field] = false
    editForm.value[field] = ''
}

const saveField = async (field) => {
    saveLoading.value = true
    try {
        const data = {}
        data[field] = editForm.value[field]
        
        const res = await updateMyInfo(data)
        if (res.status === 200) {
            userInfo.value = res.data
            editing.value[field] = false
            showToastMessage('success', '更新成功', `${getFieldName(field)}已成功更新`)
            updateLocalUser()
        } else {
            showToastMessage('error', '更新失败', res.msg || '请稍后重试')
        }
    } catch (error) {
        console.error('更新失败:', error)
        showToastMessage('error', '更新失败', '请稍后重试')
    } finally {
        saveLoading.value = false
    }
}

const getFieldName = (field) => {
    const names = {
        nick_name: '昵称',
        phone: '手机号',
        email: '邮箱'
    }
    return names[field] || field
}

const updateLocalUser = () => {
    const userStr = localStorage.getItem('user')
    if (userStr) {
        const user = JSON.parse(userStr)
        user.nick_name = userInfo.value.nick_name
        user.username = userInfo.value.username
        user.avatar = userInfo.value.avatar
        localStorage.setItem('user', JSON.stringify(user))
        store.dispatch('login', { 
            user: user, 
            level: userInfo.value.level, 
            token: localStorage.getItem('token') 
        })
    }
}

const openPasswordModal = () => {
    passwordForm.value = {
        old_password: '',
        new_password: '',
        confirm_password: ''
    }
    showPasswordModal.value = true
}

const closePasswordModal = () => {
    showPasswordModal.value = false
    passwordForm.value = {
        old_password: '',
        new_password: '',
        confirm_password: ''
    }
}

const changePassword = async () => {
    if (!passwordForm.value.old_password) {
        showToastMessage('warning', '提示', '请输入原密码')
        return
    }
    if (!passwordForm.value.new_password) {
        showToastMessage('warning', '提示', '请输入新密码')
        return
    }
    if (passwordForm.value.new_password.length < 6) {
        showToastMessage('warning', '提示', '新密码长度至少6位')
        return
    }
    if (passwordForm.value.new_password !== passwordForm.value.confirm_password) {
        showToastMessage('warning', '提示', '两次输入的新密码不一致')
        return
    }
    
    modalLoading.value = true
    try {
        const res = await updateMyInfo({
            old_password: passwordForm.value.old_password,
            new_password: passwordForm.value.new_password
        })
        if (res.status === 200) {
            userInfo.value = res.data
            closePasswordModal()
            showToastMessage('success', '修改成功', '密码已成功修改，7天内无法再次修改')
        } else {
            showToastMessage('error', '修改失败', res.msg || '请稍后重试')
        }
    } catch (error) {
        console.error('修改密码失败:', error)
        showToastMessage('error', '修改失败', '请稍后重试')
    } finally {
        modalLoading.value = false
    }
}

/**
 * 重置密码
 */
const handleResetPassword = async () => {
    if (!userInfo.value.id) {
        showToastMessage('error', '错误', '无法获取用户ID')
        return
    }
    
    resetLoading.value = true
    try {
        const res = await resPassword(userInfo.value.id)
        if (res.status === 200) {
            await fetchUserInfo()
            showToastMessage('success', '重置成功', '密码已重置为默认密码123456，7天内无法再次重置')
        } else {
            showToastMessage('error', '重置失败', res.msg || '请稍后重试')
        }
    } catch (error) {
        console.error('重置密码失败:', error)
        showToastMessage('error', '重置失败', '请稍后重试')
    } finally {
        resetLoading.value = false
    }
}

const openUsernameModal = () => {
    usernameForm.value = {
        new_username: ''
    }
    showUsernameModal.value = true
}

const closeUsernameModal = () => {
    showUsernameModal.value = false
    usernameForm.value = {
        new_username: ''
    }
}

const changeUsername = async () => {
    if (!usernameForm.value.new_username) {
        showToastMessage('warning', '提示', '请输入新用户名')
        return
    }
    if (usernameForm.value.new_username.length < 3 || usernameForm.value.new_username.length > 20) {
        showToastMessage('warning', '提示', '用户名长度必须在3-20之间')
        return
    }
    
    modalLoading.value = true
    try {
        const res = await updateMyInfo({
            new_username: usernameForm.value.new_username
        })
        if (res.status === 200) {
            userInfo.value = res.data
            closeUsernameModal()
            showToastMessage('success', '修改成功', '用户名已成功修改，半年内无法再次修改')
            updateLocalUser()
        } else {
            showToastMessage('error', '修改失败', res.msg || '请稍后重试')
        }
    } catch (error) {
        console.error('修改用户名失败:', error)
        showToastMessage('error', '修改失败', '请稍后重试')
    } finally {
        modalLoading.value = false
    }
}

/**
 * 选择系统默认头像
 * @param {string} avatarUrl - 头像URL
 */
const selectDefaultAvatar = async (avatarUrl) => {
    saveLoading.value = true
    try {
        const res = await updateMyInfo({ avatar: avatarUrl })
        if (res.status === 200) {
            userInfo.value = res.data
            showToastMessage('success', '设置成功', '头像已成功更新')
            updateLocalUser()
        } else {
            showToastMessage('error', '设置失败', res.msg || '请稍后重试')
        }
    } catch (error) {
        console.error('设置头像失败:', error)
        showToastMessage('error', '设置失败', '请稍后重试')
    } finally {
        saveLoading.value = false
    }
}

/**
 * 触发文件上传
 */
const triggerUpload = () => {
    fileInput.value?.click()
}

/**
 * 处理文件选择
 * @param {Event} event - 文件选择事件
 */
const handleFileChange = (event) => {
    const files = event.target.files
    if (!files || files.length === 0) {
        return
    }
    const file = files[0]
    if (!file) {
        showToastMessage('error', '选择失败', '未能获取到选择的文件，请重试。')
        return
    }
    processFile(file)
}

/**
 * 处理拖拽上传
 * @param {DragEvent} event - 拖拽事件
 */
const handleDrop = (event) => {
    event.preventDefault()
    event.stopPropagation()
    
    const dataTransfer = event.dataTransfer
    if (!dataTransfer) {
        showToastMessage('error', '拖拽失败', '无法获取拖拽的文件信息，请使用点击上传。')
        return
    }
    
    const files = dataTransfer.files
    if (!files || files.length === 0) {
        showToastMessage('error', '拖拽失败', '未检测到拖拽的文件。\n请确保拖拽的是文件而非文件夹。')
        return
    }
    
    if (files.length > 1) {
        showToastMessage('warning', '提示', 
            `检测到 ${files.length} 个文件。\n` +
            `一次只能上传一个图片文件。\n` +
            `将使用第一个文件: "${files[0].name}"`
        )
    }
    
    const file = files[0]
    if (!file) {
        showToastMessage('error', '拖拽失败', '无法获取拖拽的文件，请使用点击上传。')
        return
    }
    
    if (file.type === '' && file.size === 0) {
        showToastMessage('error', '拖拽失败', 
            '检测到拖拽的是文件夹而非文件。\n' +
            '请拖拽单个图片文件，或使用点击上传。'
        )
        return
    }
    
    processFile(file)
}

/**
 * 格式化文件大小显示
 * @param {number} bytes - 文件字节数
 * @returns {string} - 格式化后的文件大小
 */
const formatFileSize = (bytes) => {
    if (bytes === 0) return '0 B'
    const k = 1024
    const sizes = ['B', 'KB', 'MB', 'GB']
    const i = Math.floor(Math.log(bytes) / Math.log(k))
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i]
}

/**
 * 压缩图片到指定大小
 * @param {File} file - 原始文件
 * @param {number} maxSizeKB - 最大目标大小（KB）
 * @returns {Promise<{data: string, originalSize: number, compressedSize: number}>} - 压缩结果
 */
const compressImageToSize = (file, maxSizeKB = 45) => {
    return new Promise((resolve, reject) => {
        const reader = new FileReader()
        reader.onload = (e) => {
            const img = new Image()
            img.onload = () => {
                let width = img.width
                let height = img.height
                let quality = 0.8
                let maxWidth = 400
                let maxHeight = 400
                
                if (width > maxWidth || height > maxHeight) {
                    const ratio = Math.min(maxWidth / width, maxHeight / height)
                    width = Math.round(width * ratio)
                    height = Math.round(height * ratio)
                }
                
                const canvas = document.createElement('canvas')
                canvas.width = width
                canvas.height = height
                const ctx = canvas.getContext('2d')
                ctx.drawImage(img, 0, 0, width, height)
                
                let result = canvas.toDataURL('image/jpeg', quality)
                let resultSize = Math.round(result.length * 0.75)
                const originalSize = file.size
                const maxSizeBytes = maxSizeKB * 1024
                
                while (resultSize > maxSizeBytes && quality > 0.1) {
                    quality -= 0.1
                    result = canvas.toDataURL('image/jpeg', quality)
                    resultSize = Math.round(result.length * 0.75)
                }
                
                if (resultSize > maxSizeBytes && (width > 200 || height > 200)) {
                    width = Math.round(width * 0.7)
                    height = Math.round(height * 0.7)
                    canvas.width = width
                    canvas.height = height
                    ctx.drawImage(img, 0, 0, width, height)
                    quality = 0.7
                    result = canvas.toDataURL('image/jpeg', quality)
                    resultSize = Math.round(result.length * 0.75)
                    
                    while (resultSize > maxSizeBytes && quality > 0.1) {
                        quality -= 0.1
                        result = canvas.toDataURL('image/jpeg', quality)
                        resultSize = Math.round(result.length * 0.75)
                    }
                }
                
                resolve({
                    data: result,
                    originalSize: originalSize,
                    compressedSize: resultSize
                })
            }
            img.onerror = () => {
                reject(new Error('图片加载失败'))
            }
            img.src = e.target.result
        }
        reader.onerror = () => {
            reject(new Error('文件读取失败'))
        }
        reader.readAsDataURL(file)
    })
}

/**
 * 处理文件
 * @param {File} file - 文件对象
 */
const processFile = async (file) => {
    const fileName = file.name || '未知文件'
    const fileSize = file.size || 0
    
    if (!file.type.startsWith('image/')) {
        showToastMessage('warning', '格式错误', '请选择图片文件')
        return
    }
    
    if (fileSize > 10 * 1024 * 1024) {
        showToastMessage('error', '文件过大', 
            `文件 "${fileName}" 太大了。\n` +
            `当前大小: ${formatFileSize(fileSize)}\n` +
            `请选择小于10MB的图片，或先手动压缩。`
        )
        return
    }
    
    if (fileSize === 0) {
        showToastMessage('error', '文件无效', 
            `文件 "${fileName}" 大小为 0，可能已损坏。\n` +
            `请选择有效的图片文件。`
        )
        return
    }
    
    selectedFile.value = file
    
    try {
        showToastMessage('info', '处理中', `正在处理图片 "${fileName}"...`)
        
        const result = await compressImageToSize(file, 45)
        const originalSize = formatFileSize(result.originalSize)
        const compressedSize = formatFileSize(result.compressedSize)
        
        uploadPreview.value = result.data
        
        if (result.compressedSize < result.originalSize) {
            showToastMessage('success', '已压缩', 
                `图片已自动压缩以适应存储限制。\n` +
                `原始大小: ${originalSize}\n` +
                `压缩后大小: ${compressedSize}\n` +
                `点击"确认使用"完成上传。`
            )
        } else {
            showToastMessage('success', '准备就绪', 
                `图片已准备就绪。\n` +
                `大小: ${compressedSize}\n` +
                `点击"确认使用"完成上传。`
            )
        }
    } catch (error) {
        console.error('图片处理失败:', error)
        showToastMessage('error', '处理失败', 
            `图片处理失败。\n` +
            `错误原因: ${error.message || '未知错误'}\n` +
            `请尝试选择较小的图片或压缩后再上传。`
        )
        cancelUpload()
    }
}

/**
 * 确认上传头像
 */
const confirmUpload = async () => {
    if (!uploadPreview.value) {
        showToastMessage('warning', '提示', '请先选择要上传的图片')
        return
    }
    if (!selectedFile.value) {
        showToastMessage('warning', '提示', '未检测到选择的文件，请重新选择')
        cancelUpload()
        return
    }
    
    uploadLoading.value = true
    try {
        const res = await updateMyInfo({ avatar: uploadPreview.value })
        if (res.status === 200) {
            userInfo.value = res.data
            cancelUpload()
            showToastMessage('success', '上传成功', '头像已成功更新')
            updateLocalUser()
        } else {
            const errorMsg = res.msg || '服务器未返回具体错误信息'
            showToastMessage('error', '上传失败', 
                `头像上传失败。\n` +
                `错误原因: ${errorMsg}\n` +
                `请检查网络连接后重试，或联系管理员。`
            )
        }
    } catch (error) {
        console.error('上传头像失败:', error)
        let errorDetail = '未知错误'
        if (error.response) {
            errorDetail = `服务器返回状态码 ${error.response.status}`
            if (error.response.data && error.response.data.msg) {
                errorDetail += `: ${error.response.data.msg}`
            }
        } else if (error.request) {
            errorDetail = '服务器无响应，请检查网络连接'
        } else if (error.message) {
            errorDetail = error.message
        }
        showToastMessage('error', '上传失败', 
            `头像上传失败。\n` +
            `错误详情: ${errorDetail}\n` +
            `请稍后重试，或联系技术支持。`
        )
    } finally {
        uploadLoading.value = false
    }
}

/**
 * 取消上传
 */
const cancelUpload = () => {
    uploadPreview.value = null
    selectedFile.value = null
    if (fileInput.value) {
        fileInput.value.value = ''
    }
}

onMounted(() => {
    fetchUserInfo()
})
</script>

<style scoped>
.my-info-content {
    display: flex;
    flex-direction: column;
    flex: 1;
    overflow: hidden;
}

.content-body {
    flex: 1;
    padding: 20px;
    overflow-y: auto;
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

.info-container {
    display: flex;
    flex-direction: column;
    gap: 20px;
}

.info-card {
    background-color: white;
    border-radius: 8px;
    box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
    overflow: hidden;
}

.card-header {
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 16px 20px;
    background-color: #f8f9fa;
    border-bottom: 1px solid #e0e0e0;
}

.card-icon {
    font-size: 20px;
}

.card-header h4 {
    font-size: 16px;
    font-weight: 600;
    color: #333;
}

.card-body {
    padding: 20px;
}

.avatar-card .card-body {
    padding: 24px;
}

.avatar-preview-section {
    display: flex;
    align-items: center;
    gap: 20px;
    margin-bottom: 24px;
    padding-bottom: 24px;
    border-bottom: 1px solid #f0f0f0;
}

.current-avatar {
    width: 80px;
    height: 80px;
    border-radius: 50%;
    overflow: hidden;
    border: 3px solid #3498db;
    box-shadow: 0 4px 12px rgba(52, 152, 219, 0.2);
    display: flex;
    align-items: center;
    justify-content: center;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.current-avatar .avatar-img {
    width: 100%;
    height: 100%;
    object-fit: cover;
}

.current-avatar .avatar-placeholder {
    width: 100%;
    height: 100%;
    display: flex;
    align-items: center;
    justify-content: center;
    color: white;
    font-size: 32px;
    font-weight: 600;
}

.avatar-info h5 {
    font-size: 16px;
    font-weight: 600;
    color: #333;
    margin-bottom: 4px;
}

.avatar-info p {
    font-size: 13px;
    color: #999;
}

.avatar-selection {
    margin-bottom: 24px;
}

.section-title {
    font-size: 14px;
    font-weight: 600;
    color: #666;
    margin-bottom: 16px;
}

.default-avatars {
    display: flex;
    flex-wrap: wrap;
    gap: 16px;
}

.avatar-option {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 8px;
    padding: 12px;
    border-radius: 12px;
    cursor: pointer;
    transition: all 0.3s ease;
    border: 2px solid transparent;
}

.avatar-option:hover {
    background-color: #f5f5f5;
    border-color: #e0e0e0;
}

.avatar-option.active {
    background-color: #e6f7ff;
    border-color: #3498db;
}

.avatar-thumb {
    width: 56px;
    height: 56px;
    border-radius: 50%;
    object-fit: cover;
}

.avatar-name {
    font-size: 12px;
    color: #666;
}

.avatar-upload {
    margin-top: 24px;
}

.upload-area {
    border: 2px dashed #ddd;
    border-radius: 12px;
    padding: 32px;
    text-align: center;
    cursor: pointer;
    transition: all 0.3s ease;
    background-color: #fafafa;
}

.upload-area:hover {
    border-color: #3498db;
    background-color: #f0f7ff;
}

.upload-icon {
    font-size: 48px;
    margin-bottom: 12px;
}

.upload-text {
    font-size: 15px;
    color: #333;
    margin-bottom: 8px;
}

.upload-hint {
    font-size: 12px;
    color: #999;
}

.upload-preview {
    margin-top: 20px;
    padding: 20px;
    background-color: #f9f9f9;
    border-radius: 12px;
    display: flex;
    align-items: center;
    gap: 20px;
}

.preview-img {
    width: 80px;
    height: 80px;
    border-radius: 50%;
    object-fit: cover;
    border: 3px solid #3498db;
}

.preview-actions {
    display: flex;
    gap: 12px;
}

.confirm-upload-btn {
    padding: 10px 24px;
    background: linear-gradient(135deg, #10b981 0%, #059669 100%);
    color: white;
    border: none;
    border-radius: 6px;
    font-size: 14px;
    font-weight: 500;
    cursor: pointer;
    transition: all 0.3s ease;
}

.confirm-upload-btn:hover:not(:disabled) {
    transform: translateY(-1px);
    box-shadow: 0 4px 12px rgba(16, 185, 129, 0.3);
}

.confirm-upload-btn:disabled {
    background: #a7f3d0;
    cursor: not-allowed;
}

.cancel-upload-btn {
    padding: 10px 24px;
    background-color: #f0f0f0;
    color: #666;
    border: none;
    border-radius: 6px;
    font-size: 14px;
    cursor: pointer;
    transition: all 0.3s ease;
}

.cancel-upload-btn:hover {
    background-color: #e0e0e0;
}

.info-row {
    display: flex;
    align-items: flex-start;
    padding: 16px 0;
    border-bottom: 1px solid #f0f0f0;
}

.info-row:last-child {
    border-bottom: none;
}

.info-label {
    width: 120px;
    font-size: 14px;
    font-weight: 500;
    color: #666;
    flex-shrink: 0;
    padding-top: 8px;
}

.info-value {
    flex: 1;
    display: flex;
    align-items: center;
    gap: 12px;
    font-size: 14px;
    color: #333;
    flex-wrap: wrap;
}

.info-value.readonly {
    color: #999;
}

.info-value.restricted {
    background-color: #fff8e6;
    padding: 10px;
    border-radius: 6px;
    border: 1px solid #ffe7ba;
}

.value-with-status {
    display: flex;
    align-items: center;
    gap: 10px;
}

.status-tag {
    padding: 2px 8px;
    border-radius: 4px;
    font-size: 12px;
    font-weight: 500;
}

.status-tag.can-change {
    background-color: #e6f7ee;
    color: #10b981;
}

.status-tag.restricted {
    background-color: #fff3e0;
    color: #f59e0b;
}

.change-info {
    display: flex;
    flex-direction: column;
    gap: 4px;
}

.change-info small {
    color: #999;
    font-size: 12px;
}

.change-btn {
    padding: 6px 16px;
    background-color: #3498db;
    color: white;
    border: none;
    border-radius: 4px;
    font-size: 13px;
    cursor: pointer;
    transition: all 0.3s ease;
}

.change-btn:hover:not(:disabled) {
    background-color: #2980b9;
}

.change-btn:disabled {
    background-color: #ccc;
    cursor: not-allowed;
}

.reset-btn {
    padding: 6px 16px;
    background-color: #e74c3c;
    color: white;
    border: none;
    border-radius: 4px;
    font-size: 13px;
    cursor: pointer;
    transition: all 0.3s ease;
}

.reset-btn:hover:not(:disabled) {
    background-color: #c0392b;
}

.reset-btn:disabled {
    background-color: #f5b7b1;
    cursor: not-allowed;
}

.edit-input {
    flex: 1;
    padding: 8px 12px;
    border: 1px solid #ddd;
    border-radius: 4px;
    font-size: 14px;
    max-width: 300px;
}

.edit-input:focus {
    outline: none;
    border-color: #3498db;
}

.edit-actions {
    display: flex;
    gap: 8px;
}

.edit-btn {
    padding: 8px 16px;
    background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%);
    color: #495057;
    border: none;
    border-radius: 8px;
    font-size: 13px;
    font-weight: 500;
    cursor: pointer;
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    display: inline-flex;
    align-items: center;
    gap: 6px;
    box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
    position: relative;
    overflow: hidden;
}

.edit-btn::before {
    content: '';
    position: absolute;
    top: 0;
    left: -100%;
    width: 100%;
    height: 100%;
    background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.3), transparent);
    transition: left 0.5s ease;
}

.edit-btn:hover {
    background: linear-gradient(135deg, #e9ecef 0%, #f8f9fa 100%);
    box-shadow: 0 4px 8px rgba(0, 0, 0, 0.1);
    transform: translateY(-2px);
}

.edit-btn:hover::before {
    left: 100%;
}

.edit-btn:active {
    transform: translateY(0);
    box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
}

.save-btn {
    padding: 8px 16px;
    background: linear-gradient(135deg, #10b981 0%, #059669 100%);
    color: white;
    border: none;
    border-radius: 8px;
    font-size: 13px;
    font-weight: 500;
    cursor: pointer;
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    display: inline-flex;
    align-items: center;
    gap: 6px;
    box-shadow: 0 2px 4px rgba(16, 185, 129, 0.3);
    position: relative;
    overflow: hidden;
}

.save-btn::before {
    content: '';
    position: absolute;
    top: 0;
    left: -100%;
    width: 100%;
    height: 100%;
    background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.3), transparent);
    transition: left 0.5s ease;
}

.save-btn:hover:not(:disabled) {
    background: linear-gradient(135deg, #059669 0%, #10b981 100%);
    box-shadow: 0 4px 8px rgba(16, 185, 129, 0.4);
    transform: translateY(-2px);
}

.save-btn:hover:not(:disabled)::before {
    left: 100%;
}

.save-btn:active:not(:disabled) {
    transform: translateY(0);
    box-shadow: 0 2px 4px rgba(16, 185, 129, 0.3);
}

.save-btn:disabled {
    background: linear-gradient(135deg, #a7f3d0 0%, #86efac 100%);
    cursor: not-allowed;
    transform: none;
    box-shadow: none;
}

.cancel-btn {
    padding: 8px 16px;
    background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%);
    color: #495057;
    border: none;
    border-radius: 8px;
    font-size: 13px;
    font-weight: 500;
    cursor: pointer;
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    display: inline-flex;
    align-items: center;
    gap: 6px;
    box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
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
    background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.3), transparent);
    transition: left 0.5s ease;
}

.cancel-btn:hover {
    background: linear-gradient(135deg, #e9ecef 0%, #f8f9fa 100%);
    box-shadow: 0 4px 8px rgba(0, 0, 0, 0.1);
    transform: translateY(-2px);
}

.cancel-btn:hover::before {
    left: 100%;
}

.cancel-btn:active {
    transform: translateY(0);
    box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
}

.level-badge {
    display: inline-block;
    padding: 4px 12px;
    border-radius: 4px;
    font-size: 13px;
    font-weight: 500;
}

.level-badge.admin {
    background-color: #e6f7ee;
    color: #10b981;
}

.level-badge.readonly {
    background-color: #e6f0ff;
    color: #3b82f6;
}

.loading-container {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    padding: 60px;
}

.loading-spinner {
    width: 40px;
    height: 40px;
    border: 3px solid #f0f0f0;
    border-top-color: #3498db;
    border-radius: 50%;
    animation: spin 1s linear infinite;
}

@keyframes spin {
    to { transform: rotate(360deg); }
}

.loading-container p {
    margin-top: 16px;
    color: #666;
    font-size: 14px;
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
    width: 480px;
    max-width: 90%;
    box-shadow: 
        0 25px 50px -12px rgba(0, 0, 0, 0.25),
        0 0 0 1px rgba(255, 255, 255, 0.1) inset;
    overflow: hidden;
    transform-origin: center;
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

.form-group:last-of-type {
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

.required {
    color: #ff6b6b;
    margin-left: 2px;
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

.form-input:disabled {
    background-color: #f5f5f5;
    color: #999;
    cursor: not-allowed;
    border-color: #e5e7eb;
}

.form-tip {
    margin-top: 20px;
    padding: 14px 16px;
    background: linear-gradient(135deg, #fff8e6 0%, #fffbf0 100%);
    border-radius: 12px;
    border: 1px solid rgba(250, 173, 20, 0.3);
}

.form-tip p {
    font-size: 13px;
    color: #b45309;
    margin-bottom: 4px;
    line-height: 1.6;
}

.form-tip p:last-child {
    margin-bottom: 0;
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
    background: white;
    border: 2px solid #e5e7eb;
    border-radius: 12px;
    font-size: 14px;
    font-weight: 600;
    color: #6b7280;
    cursor: pointer;
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
}

.btn-cancel:hover {
    border-color: #d1d5db;
    background: #f9fafb;
    color: #374151;
    transform: translateY(-1px);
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
}

.btn-save:hover:not(:disabled) {
    transform: translateY(-2px);
    box-shadow: 0 6px 20px rgba(102, 126, 234, 0.45);
}

.btn-save:active:not(:disabled) {
    transform: translateY(0);
}

.btn-save:disabled {
    opacity: 0.6;
    cursor: not-allowed;
    transform: none;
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

@media (max-width: 768px) {
    .info-row {
        flex-direction: column;
        gap: 8px;
    }
    
    .info-label {
        width: 100%;
        padding-top: 0;
    }
    
    .info-value {
        width: 100%;
    }
    
    .edit-input {
        max-width: 100%;
    }
    
    .avatar-preview-section {
        flex-direction: column;
        text-align: center;
    }
    
    .default-avatars {
        justify-content: center;
    }
    
    .upload-preview {
        flex-direction: column;
        text-align: center;
    }
}
</style>
