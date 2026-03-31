<template>
    <div class="message-center-container">
        <div class="page-header">
            <h2 class="page-title">
                <svg viewBox="0 0 24 24" width="28" height="28" stroke="currentColor" stroke-width="2" fill="none" class="title-icon">
                    <path d="M18 8A6 6 0 0 0 6 8c0 7-3 9-3 9h18s-3-2-3-9"></path>
                    <path d="M13.73 21a2 2 0 0 1-3.46 0"></path>
                </svg>
                消息中心
            </h2>
            <div class="header-actions">
                <button class="btn btn-primary" @click="showApplyModal = true" v-if="!user?.team_id">
                    <span class="btn-icon">+</span>
                    申请加入团队
                </button>
            </div>
        </div>

        <div class="tabs-container">
            <div class="tabs">
                <div 
                    class="tab-item" 
                    :class="{ active: activeTab === 'received_invites' }"
                    @click="activeTab = 'received_invites'"
                >
                    <span class="tab-text">收到的邀请</span>
                    <span v-if="receivedInvites.filter(i => i.invite_type === 1 && i.status === 0).length > 0" class="badge">
                        {{ receivedInvites.filter(i => i.invite_type === 1 && i.status === 0).length }}
                    </span>
                </div>
                <div 
                    class="tab-item" 
                    :class="{ active: activeTab === 'received_applies' }"
                    @click="activeTab = 'received_applies'"
                    v-if="user?.level === 0"
                >
                    <span class="tab-text">收到的申请</span>
                    <span v-if="receivedInvites.filter(i => i.invite_type === 2 && i.status === 0).length > 0" class="badge">
                        {{ receivedInvites.filter(i => i.invite_type === 2 && i.status === 0).length }}
                    </span>
                </div>
                <div 
                    class="tab-item" 
                    :class="{ active: activeTab === 'sent_invites' }"
                    @click="activeTab = 'sent_invites'"
                    v-if="user?.level === 0"
                >
                    <span class="tab-text">发出的邀请</span>
                </div>
                <div 
                    class="tab-item" 
                    :class="{ active: activeTab === 'sent_applies' }"
                    @click="activeTab = 'sent_applies'"
                >
                    <span class="tab-text">发出的申请</span>
                </div>
            </div>

            <div class="tab-content">
                <!-- 收到的邀请 -->
                <div v-if="activeTab === 'received_invites'" class="tab-panel">
                    <div class="section-desc">
                        <svg viewBox="0 0 24 24" width="16" height="16" stroke="currentColor" stroke-width="2" fill="none">
                            <circle cx="12" cy="12" r="10"></circle>
                            <line x1="12" y1="16" x2="12" y2="12"></line>
                            <line x1="12" y1="8" x2="12.01" y2="8"></line>
                        </svg>
                        其他团队管理员邀请您加入他们的团队，您可以选择接受或拒绝
                    </div>
                    <div v-if="loading" class="loading-state">
                        <div class="spinner"></div>
                        <p>加载中...</p>
                    </div>
                    <div v-else-if="filteredReceivedInvites.length === 0" class="empty-state">
                        <div class="empty-icon">
                            <svg viewBox="0 0 24 24" width="64" height="64" stroke="currentColor" stroke-width="1.5" fill="none">
                                <path d="M22 17.66l-4.25-4.25-1.41 1.41L19.88 18.4 5 18.4 5 16.9l14.88-.01-3.54-3.53 1.41-1.41z"></path>
                            </svg>
                        </div>
                        <p class="empty-text">暂无收到的邀请</p>
                    </div>
                    <div v-else class="message-list">
                        <div v-for="invite in filteredReceivedInvites" :key="invite.id" class="message-card" :class="{ 'unread': invite.status === 0 }">
                            <div class="message-header">
                                <div class="sender-info">
                                    <div class="avatar">
                                        {{ (invite.inviter_nick_name || invite.inviter_name || '?').charAt(0).toUpperCase() }}
                                    </div>
                                    <div class="sender-details">
                                        <h4 class="sender-name">{{ invite.inviter_nick_name || invite.inviter_name }}</h4>
                                        <p class="message-meta">
                                            邀请您加入团队 <strong>{{ invite.team_name }}</strong>
                                        </p>
                                    </div>
                                </div>
                                <div class="message-time">
                                    {{ invite.create_time }}
                                </div>
                            </div>
                            <div class="message-body" v-if="invite.message">
                                <p class="message-content">{{ invite.message }}</p>
                            </div>
                            <div class="message-footer">
                                <div class="status-info">
                                    <span class="status-badge" :class="getStatusClass(invite.status)">
                                        {{ getStatusText(invite.status) }}
                                    </span>
                                    <span class="level-info" v-if="invite.invite_level !== undefined">
                                        权限等级: Lv.{{ invite.invite_level }}
                                    </span>
                                </div>
                                <div v-if="invite.status === 0" class="message-actions">
                                    <button class="btn btn-sm btn-success" @click="handleRespondInvite(invite.id, 1)">
                                        接受邀请
                                    </button>
                                    <button class="btn btn-sm btn-danger" @click="handleRespondInvite(invite.id, 2)">
                                        拒绝
                                    </button>
                                </div>
                            </div>
                        </div>
                    </div>
                </div>

                <!-- 收到的申请 -->
                <div v-if="activeTab === 'received_applies'" class="tab-panel">
                    <div class="section-desc">
                        <svg viewBox="0 0 24 24" width="16" height="16" stroke="currentColor" stroke-width="2" fill="none">
                            <circle cx="12" cy="12" r="10"></circle>
                            <line x1="12" y1="16" x2="12" y2="12"></line>
                            <line x1="12" y1="8" x2="12.01" y2="8"></line>
                        </svg>
                        有用户申请加入您的团队，请审核处理
                    </div>
                    <div v-if="loading" class="loading-state">
                        <div class="spinner"></div>
                        <p>加载中...</p>
                    </div>
                    <div v-else-if="filteredReceivedApplies.length === 0" class="empty-state">
                        <div class="empty-icon">
                            <svg viewBox="0 0 24 24" width="64" height="64" stroke="currentColor" stroke-width="1.5" fill="none">
                                <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path>
                                <polyline points="14 2 14 8 20 8"></polyline>
                            </svg>
                        </div>
                        <p class="empty-text">暂无收到的申请</p>
                    </div>
                    <div v-else class="message-list">
                        <div v-for="apply in filteredReceivedApplies" :key="apply.id" class="message-card" :class="{ 'unread': apply.status === 0 }">
                            <div class="message-header">
                                <div class="sender-info">
                                    <div class="avatar">
                                        {{ (apply.inviter_nick_name || apply.inviter_name || '?').charAt(0).toUpperCase() }}
                                    </div>
                                    <div class="sender-details">
                                        <h4 class="sender-name">{{ apply.inviter_nick_name || apply.inviter_name }}</h4>
                                        <p class="message-meta">
                                            申请加入您的团队 <strong>{{ apply.team_name }}</strong>
                                        </p>
                                    </div>
                                </div>
                                <div class="message-time">
                                    {{ apply.create_time }}
                                </div>
                            </div>
                            <div class="message-body" v-if="apply.message">
                                <p class="message-content">{{ apply.message }}</p>
                            </div>
                            <div class="message-footer">
                                <div class="status-info">
                                    <span class="status-badge" :class="getStatusClass(apply.status)">
                                        {{ getStatusText(apply.status) }}
                                    </span>
                                    <span class="level-info" v-if="apply.invite_level !== undefined">
                                        期望等级: Lv.{{ apply.invite_level }}
                                    </span>
                                </div>
                                <div v-if="apply.status === 0" class="message-actions">
                                    <button class="btn btn-sm btn-success" @click="openRespondApplyModal(apply)">
                                        同意申请
                                    </button>
                                    <button class="btn btn-sm btn-danger" @click="handleRespondApply(apply.id, 2)">
                                        拒绝
                                    </button>
                                </div>
                            </div>
                        </div>
                    </div>
                </div>

                <!-- 发出的邀请 -->
                <div v-if="activeTab === 'sent_invites'" class="tab-panel">
                    <div class="section-desc">
                        <svg viewBox="0 0 24 24" width="16" height="16" stroke="currentColor" stroke-width="2" fill="none">
                            <circle cx="12" cy="12" r="10"></circle>
                            <line x1="12" y1="16" x2="12" y2="12"></line>
                            <line x1="12" y1="8" x2="12.01" y2="8"></line>
                        </svg>
                        您邀请其他用户加入团队的记录
                    </div>
                    <div v-if="loading" class="loading-state">
                        <div class="spinner"></div>
                        <p>加载中...</p>
                    </div>
                    <div v-else-if="filteredSentInvites.length === 0" class="empty-state">
                        <div class="empty-icon">
                            <svg viewBox="0 0 24 24" width="64" height="64" stroke="currentColor" stroke-width="1.5" fill="none">
                                <path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"></path>
                                <circle cx="9" cy="7" r="4"></circle>
                                <path d="M23 21v-2a4 4 0 0 0-3-3.87"></path>
                                <path d="M16 3.13a4 4 0 0 1 0 7.75"></path>
                            </svg>
                        </div>
                        <p class="empty-text">暂无发出的邀请</p>
                    </div>
                    <div v-else class="message-list">
                        <div v-for="invite in filteredSentInvites" :key="invite.id" class="message-card">
                            <div class="message-header">
                                <div class="sender-info">
                                    <div class="avatar sent">
                                        <svg viewBox="0 0 24 24" width="20" height="20" stroke="currentColor" stroke-width="2" fill="none">
                                            <line x1="22" y1="2" x2="11" y2="13"></line>
                                            <polygon points="22 2 15 22 11 13 2 9 22 2"></polygon>
                                        </svg>
                                    </div>
                                    <div class="sender-details">
                                        <h4 class="sender-name">邀请 {{ invite.invitee_nick_name || invite.invitee_name }}</h4>
                                        <p class="message-meta">
                                            加入团队 <strong>{{ invite.team_name }}</strong>
                                        </p>
                                    </div>
                                </div>
                                <div class="message-time">
                                    {{ invite.create_time }}
                                </div>
                            </div>
                            <div class="message-body" v-if="invite.message">
                                <p class="message-content">{{ invite.message }}</p>
                            </div>
                            <div class="message-footer">
                                <div class="status-info">
                                    <span class="status-badge" :class="getStatusClass(invite.status)">
                                        {{ getStatusText(invite.status) }}
                                    </span>
                                    <span class="level-info">
                                        邀请等级: Lv.{{ invite.invite_level }}
                                    </span>
                                </div>
                                <div v-if="invite.status === 0" class="message-actions">
                                    <button class="btn btn-sm btn-secondary" @click="cancelInvite(invite.id)">
                                        撤销邀请
                                    </button>
                                </div>
                            </div>
                        </div>
                    </div>
                </div>

                <!-- 发出的申请 -->
                <div v-if="activeTab === 'sent_applies'" class="tab-panel">
                    <div class="section-desc">
                        <svg viewBox="0 0 24 24" width="16" height="16" stroke="currentColor" stroke-width="2" fill="none">
                            <circle cx="12" cy="12" r="10"></circle>
                            <line x1="12" y1="16" x2="12" y2="12"></line>
                            <line x1="12" y1="8" x2="12.01" y2="8"></line>
                        </svg>
                        您申请加入其他团队的记录
                    </div>
                    <div v-if="loading" class="loading-state">
                        <div class="spinner"></div>
                        <p>加载中...</p>
                    </div>
                    <div v-else-if="filteredSentApplies.length === 0" class="empty-state">
                        <div class="empty-icon">
                            <svg viewBox="0 0 24 24" width="64" height="64" stroke="currentColor" stroke-width="1.5" fill="none">
                                <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path>
                                <polyline points="14 2 14 8 20 8"></polyline>
                            </svg>
                        </div>
                        <p class="empty-text">暂无发出的申请</p>
                    </div>
                    <div v-else class="message-list">
                        <div v-for="apply in filteredSentApplies" :key="apply.id" class="message-card">
                            <div class="message-header">
                                <div class="sender-info">
                                    <div class="avatar sent">
                                        <svg viewBox="0 0 24 24" width="20" height="20" stroke="currentColor" stroke-width="2" fill="none">
                                            <line x1="22" y1="2" x2="11" y2="13"></line>
                                            <polygon points="22 2 15 22 11 13 2 9 22 2"></polygon>
                                        </svg>
                                    </div>
                                    <div class="sender-details">
                                        <h4 class="sender-name">申请加入 {{ apply.team_name }}</h4>
                                        <p class="message-meta">
                                            等待管理员审核
                                        </p>
                                    </div>
                                </div>
                                <div class="message-time">
                                    {{ apply.create_time }}
                                </div>
                            </div>
                            <div class="message-body" v-if="apply.message">
                                <p class="message-content">{{ apply.message }}</p>
                            </div>
                            <div class="message-footer">
                                <div class="status-info">
                                    <span class="status-badge" :class="getStatusClass(apply.status)">
                                        {{ getStatusText(apply.status) }}
                                    </span>
                                    <span class="level-info">
                                        期望等级: Lv.{{ apply.invite_level }}
                                    </span>
                                </div>
                                <div v-if="apply.status === 0" class="message-actions">
                                    <button class="btn btn-sm btn-secondary" @click="cancelInvite(apply.id)">
                                        撤销申请
                                    </button>
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </div>

        <!-- 申请加入团队弹窗 -->
        <div v-if="showApplyModal" class="modal-overlay" @click="closeApplyModal">
            <div class="modal-content apply-modal" @click.stop>
                <div class="modal-header">
                    <h3>申请加入团队</h3>
                    <button class="close-btn" @click="closeApplyModal">×</button>
                </div>
                <div class="modal-body">
                    <div class="form-item">
                        <label class="form-label">团队名称 <span class="required">*</span></label>
                        <input 
                            type="text" 
                            v-model="applyForm.team_name"
                            placeholder="请输入要加入的团队名称" 
                            class="form-input"
                            maxlength="64"
                        >
                        <div v-if="applyErrors.team_name" class="error-text">{{ applyErrors.team_name }}</div>
                    </div>
                    <div class="form-item">
                        <label class="form-label">
                            期望权限等级
                            <span class="required">*</span>
                        </label>
                        <div class="level-selector">
                            <div 
                                class="level-option"
                                :class="{ selected: applyForm.expected_level === 0 }"
                                @click="applyForm.expected_level = 0"
                            >
                                <div class="level-radio"></div>
                                <span class="level-text">0级（管理员）</span>
                            </div>
                            <div 
                                class="level-option"
                                :class="{ selected: applyForm.expected_level === 1 }"
                                @click="applyForm.expected_level = 1"
                            >
                                <div class="level-radio"></div>
                                <span class="level-text">1级（普通用户）</span>
                            </div>
                            <div 
                                class="level-option"
                                :class="{ selected: applyForm.expected_level !== 0 && applyForm.expected_level !== 1 }"
                                @click="applyForm.expected_level = 2"
                            >
                                <div class="level-radio"></div>
                                <span class="level-text">其他级</span>
                            </div>
                            <div v-if="applyForm.expected_level !== 0 && applyForm.expected_level !== 1" class="custom-level-input">
                                <input 
                                    type="number" 
                                    v-model.number="applyForm.expected_level"
                                    min="2"
                                    max="10"
                                    placeholder="请输入等级(2-10)"
                                    class="form-input"
                                >
                            </div>
                        </div>
                        <div v-if="applyErrors.expected_level" class="error-text">{{ applyErrors.expected_level }}</div>
                    </div>
                    <div class="form-item">
                        <label class="form-label">申请留言</label>
                        <textarea 
                            v-model="applyForm.message"
                            placeholder="请输入申请留言（可选）" 
                            class="form-textarea"
                            rows="3"
                            maxlength="256"
                        ></textarea>
                    </div>
                </div>
                <div class="modal-footer">
                    <button class="cancel-btn" @click="closeApplyModal">取消</button>
                    <button class="confirm-btn" @click="submitApply" :disabled="applyLoading">
                        {{ applyLoading ? '提交中...' : '提交申请' }}
                    </button>
                </div>
            </div>
        </div>

        <!-- 处理申请弹窗 -->
        <div v-if="showRespondModal" class="modal-overlay" @click="closeRespondModal">
            <div class="modal-content respond-modal" @click.stop>
                <div class="modal-header">
                    <h3>处理申请</h3>
                    <button class="close-btn" @click="closeRespondModal">×</button>
                </div>
                <div class="modal-body">
                    <div class="form-item">
                        <label class="form-label">申请人</label>
                        <div class="team-display">{{ currentApply?.inviter_nick_name || currentApply?.inviter_name }}</div>
                    </div>
                    <div class="form-item">
                        <label class="form-label">
                            授予权限等级
                            <span class="required">*</span>
                        </label>
                        <div class="level-selector">
                            <div 
                                class="level-option"
                                :class="{ selected: respondForm.final_level === 0 }"
                                @click="respondForm.final_level = 0"
                            >
                                <div class="level-radio"></div>
                                <span class="level-text">0级（管理员）</span>
                            </div>
                            <div 
                                class="level-option"
                                :class="{ selected: respondForm.final_level === 1 }"
                                @click="respondForm.final_level = 1"
                            >
                                <div class="level-radio"></div>
                                <span class="level-text">1级（普通用户）</span>
                            </div>
                            <div 
                                class="level-option"
                                :class="{ selected: respondForm.final_level !== 0 && respondForm.final_level !== 1 }"
                                @click="respondForm.final_level = 2"
                            >
                                <div class="level-radio"></div>
                                <span class="level-text">其他级</span>
                            </div>
                            <div v-if="respondForm.final_level !== 0 && respondForm.final_level !== 1" class="custom-level-input">
                                <input 
                                    type="number" 
                                    v-model.number="respondForm.final_level"
                                    min="2"
                                    max="10"
                                    placeholder="请输入等级(2-10)"
                                    class="form-input"
                                >
                            </div>
                        </div>
                        <p class="help-text">此等级将在同意申请后授予用户</p>
                    </div>
                </div>
                <div class="modal-footer">
                    <button class="cancel-btn" @click="closeRespondModal">取消</button>
                    <button class="confirm-btn btn-success" @click="submitRespondApply(true)" :disabled="respondLoading">
                        {{ respondLoading ? '处理中...' : '同意' }}
                    </button>
                    <button class="confirm-btn btn-danger" @click="submitRespondApply(false)" :disabled="respondLoading">
                        {{ respondLoading ? '处理中...' : '拒绝' }}
                    </button>
                </div>
            </div>
        </div>

        <!-- Toast 通知 -->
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

        <!-- 确认弹窗 -->
        <div v-if="showConfirmModal" class="modal-overlay" @click.self="closeConfirmModal">
            <div class="modal-content confirm-modal" @click.stop>
                <div class="modal-header">
                    <h3>{{ confirmTitle }}</h3>
                    <button class="close-btn" @click="closeConfirmModal">×</button>
                </div>
                <div class="modal-body">
                    <div class="confirm-icon-wrapper" :class="confirmModalType">
                        <div v-if="confirmModalType === 'danger'" class="confirm-icon danger">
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
                    <p class="confirm-message">{{ confirmMessage }}</p>
                </div>
                <div class="modal-footer">
                    <button class="cancel-btn" @click="closeConfirmModal">取消</button>
                    <button class="confirm-btn" :class="confirmModalType" @click="handleConfirm">确定</button>
                </div>
            </div>
        </div>
    </div>
</template>

<script setup>
import { ref, onMounted, computed, reactive, nextTick } from 'vue'
import { useStore } from 'vuex'
import { getMyInvites, applyToTeam, respondToInvite, cancelInvite as cancelInviteApi } from '../api/index'

const store = useStore()
const user = computed(() => store.getters.user)

const activeTab = ref('received_invites')
const loading = ref(false)
const showApplyModal = ref(false)
const showRespondModal = ref(false)
const applyLoading = ref(false)
const respondLoading = ref(false)
const currentApply = ref(null)
const scrollPosition = ref(0)

const sentInvites = ref([])
const receivedInvites = ref([])

const applyForm = reactive({
    team_name: '',
    expected_level: 1,
    message: ''
})

const applyErrors = reactive({
    team_name: '',
    expected_level: ''
})

const respondForm = reactive({
    final_level: 1
})

// Toast 通知相关
const showToast = ref(false)
const toastType = ref('success')
const toastTitle = ref('')
const toastMessage = ref('')
const toastDuration = ref(3000)
const toastKey = ref(0)
let toastTimer = null

/**
 * 显示 Toast 通知
 * @param {string} type - 类型: success/error/warning
 * @param {string} title - 标题
 * @param {string} message - 消息内容
 * @param {number} duration - 持续时间(毫秒)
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
 * 隐藏 Toast 通知
 */
const hideToast = () => {
    showToast.value = false
    if (toastTimer) {
        clearTimeout(toastTimer)
        toastTimer = null
    }
}

// 确认弹窗相关
const showConfirmModal = ref(false)
const confirmTitle = ref('确认操作')
const confirmMessage = ref('')
const confirmModalType = ref('danger')
let confirmCallback = null

/**
 * 显示确认弹窗
 * @param {Object} options - 配置选项
 * @param {string} options.title - 弹窗标题
 * @param {string} options.message - 提示消息
 * @param {string} options.type - 类型: danger/info
 * @param {Function} options.callback - 确认回调函数
 */
const showConfirmDialog = (options) => {
    confirmTitle.value = options.title || '确认操作'
    confirmMessage.value = options.message || ''
    confirmModalType.value = options.type || 'danger'
    confirmCallback = options.callback || null
    showConfirmModal.value = true
}

/**
 * 关闭确认弹窗
 */
const closeConfirmModal = () => {
    showConfirmModal.value = false
    confirmCallback = null
}

/**
 * 处理确认操作
 */
const handleConfirm = () => {
    if (confirmCallback) {
        confirmCallback()
    }
    showConfirmModal.value = false
}

const filteredReceivedInvites = computed(() => {
    return receivedInvites.value.filter(i => i.invite_type === 1)
})

const filteredReceivedApplies = computed(() => {
    return receivedInvites.value.filter(i => i.invite_type === 2)
})

const filteredSentInvites = computed(() => {
    return sentInvites.value.filter(i => i.invite_type === 1)
})

const filteredSentApplies = computed(() => {
    return sentInvites.value.filter(i => i.invite_type === 2)
})

const saveScrollPosition = () => {
    const container = document.querySelector('.message-center-container')
    if (container) {
        scrollPosition.value = container.scrollTop
        console.log('[滚动保存] 位置:', scrollPosition.value)
    }
}

const restoreScrollPosition = () => {
    const container = document.querySelector('.message-center-container')
    if (container && scrollPosition.value > 0) {
        container.scrollTop = scrollPosition.value
        console.log('[滚动恢复] 位置:', scrollPosition.value)
    }
}

const fetchMyInvites = async (preserveScroll = false) => {
    if (preserveScroll) {
        saveScrollPosition()
    }
    
    loading.value = true
    try {
        const [sentRes, receivedRes] = await Promise.all([
            getMyInvites('sent'),
            getMyInvites('received')
        ])
        
        console.log('sentRes:', sentRes)
        console.log('receivedRes:', receivedRes)
        
        if (sentRes && sentRes.data) {
            sentInvites.value = sentRes.data.invites || []
        }
        if (receivedRes && receivedRes.data) {
            receivedInvites.value = receivedRes.data.invites || []
        }
        
        if (preserveScroll) {
            nextTick(() => {
                restoreScrollPosition()
            })
        }
    } catch (error) {
        console.error('获取邀请列表失败:', error)
    } finally {
        loading.value = false
    }
}

const openApplyModal = () => {
    applyForm.team_name = ''
    applyForm.expected_level = 1
    applyForm.message = ''
    applyErrors.team_name = ''
    applyErrors.expected_level = ''
    showApplyModal.value = true
}

const closeApplyModal = () => {
    showApplyModal.value = false
    applyForm.team_name = ''
    applyForm.expected_level = 1
    applyForm.message = ''
    applyErrors.team_name = ''
    applyErrors.expected_level = ''
}

const validateApplyForm = () => {
    applyErrors.team_name = ''
    applyErrors.expected_level = ''
    
    if (!applyForm.team_name.trim()) {
        applyErrors.team_name = '请输入团队名称'
        return false
    }
    
    if (applyForm.expected_level === undefined || applyForm.expected_level === null || applyForm.expected_level < 0) {
        applyErrors.expected_level = '权限等级必须大于等于 0'
        return false
    }
    
    return true
}

const submitApply = async () => {
    if (!validateApplyForm()) {
        return
    }
    
    applyLoading.value = true
    
    try {
        const response = await applyToTeam({
            team_name: applyForm.team_name.trim(),
            expected_level: applyForm.expected_level,
            message: applyForm.message
        })
        
        if (response.status === 201 || response.status === 200) {
            closeApplyModal()
            fetchMyInvites(true)
            showToastMessage('success', '申请成功', '申请提交成功，等待管理员审核')
        }
    } catch (error) {
        console.error('提交申请失败:', error)
        applyErrors.team_name = error.response?.data?.msg || error.response?.data?.message || error.message || '提交申请失败，请稍后重试'
    } finally {
        applyLoading.value = false
    }
}

const cancelInvite = async (inviteId) => {
    showConfirmDialog({
        title: '确认撤销',
        message: '确定要撤销吗？',
        type: 'danger',
        callback: async () => {
            try {
                const response = await cancelInviteApi(inviteId)
                if (response.status === 200) {
                    fetchMyInvites(true)
                    showToastMessage('success', '操作成功', '已撤销')
                }
            } catch (error) {
                console.error('撤销失败:', error)
                showToastMessage('error', '操作失败', error.response?.data?.msg || error.message || '撤销失败，请稍后重试')
            }
        }
    })
}

const handleRespondInvite = async (inviteId, status) => {
    const isAccept = status === 1
    showConfirmDialog({
        title: isAccept ? '确认接受' : '确认拒绝',
        message: isAccept ? '确定要接受这个邀请吗？接受后将加入该团队。' : '确定要拒绝这个邀请吗？',
        type: isAccept ? 'info' : 'danger',
        callback: async () => {
            try {
                const response = await respondToInvite(inviteId, { status })
                
                if (response.status === 200) {
                    fetchMyInvites(true)
                    if (isAccept) {
                        showToastMessage('success', '加入成功', '已接受邀请，您已成功加入团队')
                        setTimeout(() => {
                            window.location.reload()
                        }, 1500)
                    } else {
                        showToastMessage('success', '操作成功', '已拒绝邀请')
                    }
                }
            } catch (error) {
                console.error('处理邀请失败:', error)
                showToastMessage('error', '操作失败', error.response?.data?.msg || error.response?.data?.message || error.message || '处理邀请失败，请稍后重试')
            }
        }
    })
}

const openRespondApplyModal = (apply) => {
    currentApply.value = apply
    respondForm.final_level = apply.invite_level || 1
    showRespondModal.value = true
}

const closeRespondModal = () => {
    showRespondModal.value = false
    currentApply.value = null
    respondForm.final_level = 1
}

const handleRespondApply = async (applyId, status) => {
    showConfirmDialog({
        title: '确认拒绝',
        message: '确定要拒绝这个申请吗？',
        type: 'danger',
        callback: async () => {
            try {
                const response = await respondToInvite(applyId, { status })
                
                if (response.status === 200) {
                    fetchMyInvites(true)
                    showToastMessage('success', '操作成功', '已拒绝申请')
                }
            } catch (error) {
                console.error('处理申请失败:', error)
                showToastMessage('error', '操作失败', error.response?.data?.msg || error.response?.data?.message || error.message || '处理申请失败，请稍后重试')
            }
        }
    })
}

const submitRespondApply = async (agree) => {
    if (!currentApply.value) return
    
    respondLoading.value = true
    
    try {
        const data = {
            status: agree ? 1 : 2
        }
        if (agree) {
            data.final_level = respondForm.final_level
        }
        
        const response = await respondToInvite(currentApply.value.id, data)
        
        if (response.status === 200) {
            closeRespondModal()
            fetchMyInvites(true)
            showToastMessage('success', '操作成功', agree ? '已同意申请，用户已加入团队' : '已拒绝申请')
        }
    } catch (error) {
        console.error('处理申请失败:', error)
        showToastMessage('error', '操作失败', error.response?.data?.msg || error.response?.data?.message || error.message || '处理申请失败，请稍后重试')
    } finally {
        respondLoading.value = false
    }
}

const getStatusClass = (status) => {
    const statusMap = {
        0: 'status-pending',
        1: 'status-success',
        2: 'status-danger'
    }
    return statusMap[status] || ''
}

const getStatusText = (status) => {
    const statusMap = {
        0: '待处理',
        1: '已同意',
        2: '已拒绝'
    }
    return statusMap[status] || '未知'
}

onMounted(() => {
    fetchMyInvites()
})
</script>

<style scoped>
.message-center-container {
    padding: 24px;
    min-height: 100vh;
    height: 100%;
    background-color: #f5f7fa;
    overflow-y: auto;
    position: relative;
}

.page-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 24px;
}

.page-title {
    font-size: 24px;
    font-weight: 600;
    color: #333;
    margin: 0;
    display: flex;
    align-items: center;
    gap: 12px;
}

.title-icon {
    color: #667eea;
}

.header-actions {
    display: flex;
    gap: 12px;
}

.btn {
    padding: 10px 20px;
    border: none;
    border-radius: 6px;
    font-size: 14px;
    font-weight: 500;
    cursor: pointer;
    transition: all 0.3s ease;
    display: inline-flex;
    align-items: center;
    gap: 8px;
}

.btn-primary {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
}

.btn-primary:hover {
    background: linear-gradient(135deg, #764ba2 0%, #667eea 100%);
    transform: translateY(-2px);
    box-shadow: 0 4px 12px rgba(102, 126, 234, 0.4);
}

.btn-success {
    background: linear-gradient(135deg, #52c41a 0%, #389e0d 100%);
    color: white;
}

.btn-success:hover {
    background: linear-gradient(135deg, #389e0d 0%, #52c41a 100%);
    transform: translateY(-2px);
    box-shadow: 0 4px 12px rgba(82, 196, 26, 0.4);
}

.btn-danger {
    background: linear-gradient(135deg, #ff4d4f 0%, #cf1322 100%);
    color: white;
}

.btn-danger:hover {
    background: linear-gradient(135deg, #cf1322 0%, #ff4d4f 100%);
    transform: translateY(-2px);
    box-shadow: 0 4px 12px rgba(255, 77, 79, 0.4);
}

.btn-secondary {
    background: linear-gradient(135deg, #f0f0f0 0%, #d9d9d9 100%);
    color: #666;
}

.btn-secondary:hover {
    background: linear-gradient(135deg, #d9d9d9 0%, #f0f0f0 100%);
    transform: translateY(-2px);
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.btn-sm {
    padding: 6px 12px;
    font-size: 13px;
}

.btn-icon {
    font-size: 18px;
    font-weight: bold;
}

.tabs-container {
    background: white;
    border-radius: 12px;
    box-shadow: 0 2px 12px rgba(0, 0, 0, 0.08);
    overflow: hidden;
}

.tabs {
    display: flex;
    border-bottom: 2px solid #f0f0f0;
    padding: 0 16px;
    background: #fafafa;
}

.tab-item {
    padding: 16px 20px;
    cursor: pointer;
    font-size: 14px;
    font-weight: 500;
    color: #666;
    transition: all 0.3s ease;
    position: relative;
    display: flex;
    align-items: center;
    gap: 8px;
}

.tab-item:hover {
    color: #667eea;
    background-color: #f5f5ff;
}

.tab-item.active {
    color: #667eea;
    font-weight: 600;
}

.tab-item.active::after {
    content: '';
    position: absolute;
    bottom: -2px;
    left: 0;
    right: 0;
    height: 2px;
    background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
}

.tab-text {
    display: inline-block;
}

.badge {
    background: linear-gradient(135deg, #ff6b6b 0%, #ee5a5a 100%);
    color: white;
    font-size: 11px;
    padding: 2px 8px;
    border-radius: 10px;
    min-width: 18px;
    text-align: center;
    font-weight: 600;
}

.tab-content {
    padding: 24px;
}

.tab-panel {
    min-height: 400px;
}

.section-desc {
    display: flex;
    align-items: center;
    gap: 8px;
    padding: 12px 16px;
    background: linear-gradient(135deg, #f0f5ff 0%, #e6f0ff 100%);
    border-radius: 8px;
    margin-bottom: 20px;
    color: #667eea;
    font-size: 13px;
}

.loading-state {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    padding: 60px 20px;
    color: #999;
}

.spinner {
    width: 40px;
    height: 40px;
    border: 4px solid #f3f3f3;
    border-top: 4px solid #667eea;
    border-radius: 50%;
    animation: spin 1s linear infinite;
    margin-bottom: 16px;
}

@keyframes spin {
    0% { transform: rotate(0deg); }
    100% { transform: rotate(360deg); }
}

.empty-state {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    padding: 60px 20px;
    color: #999;
}

.empty-icon {
    margin-bottom: 20px;
    opacity: 0.3;
}

.empty-text {
    font-size: 16px;
    margin: 0;
}

.message-list {
    display: flex;
    flex-direction: column;
    gap: 16px;
}

.message-card {
    background: white;
    border: 1px solid #e8e8e8;
    border-radius: 10px;
    padding: 20px;
    transition: all 0.3s ease;
}

.message-card:hover {
    border-color: #667eea;
    box-shadow: 0 4px 12px rgba(102, 126, 234, 0.1);
}

.message-card.unread {
    border-left: 4px solid #667eea;
    background: linear-gradient(90deg, #f8f9ff 0%, white 100%);
}

.message-header {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    margin-bottom: 12px;
}

.sender-info {
    display: flex;
    align-items: center;
    gap: 12px;
}

.avatar {
    width: 44px;
    height: 44px;
    border-radius: 50%;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 18px;
    font-weight: 600;
    flex-shrink: 0;
}

.avatar.sent {
    background: linear-gradient(135deg, #52c41a 0%, #389e0d 100%);
}

.sender-details {
    flex: 1;
}

.sender-name {
    font-size: 16px;
    font-weight: 600;
    color: #333;
    margin: 0 0 4px 0;
}

.message-meta {
    font-size: 13px;
    color: #999;
    margin: 0;
}

.message-meta strong {
    color: #667eea;
}

.message-time {
    font-size: 12px;
    color: #bbb;
    white-space: nowrap;
}

.message-body {
    margin-bottom: 16px;
}

.message-content {
    font-size: 14px;
    color: #666;
    margin: 0;
    padding: 12px;
    background-color: #f9f9f9;
    border-radius: 6px;
    line-height: 1.6;
}

.message-footer {
    display: flex;
    justify-content: space-between;
    align-items: center;
}

.status-info {
    display: flex;
    align-items: center;
    gap: 12px;
}

.status-badge {
    padding: 4px 12px;
    border-radius: 12px;
    font-size: 12px;
    font-weight: 500;
}

.status-pending {
    background-color: #fff7e6;
    color: #fa8c16;
    border: 1px solid #ffd591;
}

.status-success {
    background-color: #f6ffed;
    color: #52c41a;
    border: 1px solid #b7eb8f;
}

.status-danger {
    background-color: #fff1f0;
    color: #ff4d4f;
    border: 1px solid #ffa39e;
}

.level-info {
    font-size: 12px;
    color: #999;
}

.message-actions {
    display: flex;
    gap: 8px;
}

.modal-overlay {
    position: fixed;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background-color: rgba(0, 0, 0, 0.5);
    display: flex;
    align-items: center;
    justify-content: center;
    z-index: 2000;
    animation: fadeIn 0.3s ease;
}

.modal-content {
    background-color: white;
    border-radius: 12px;
    box-shadow: 0 10px 30px rgba(0, 0, 0, 0.2);
    width: 500px;
    max-width: 90%;
    animation: slideIn 0.3s ease;
}

.modal-header {
    padding: 20px;
    border-bottom: 1px solid #eee;
    display: flex;
    justify-content: space-between;
    align-items: center;
}

.modal-header h3 {
    margin: 0;
    color: #333;
    font-size: 18px;
    font-weight: 600;
}

.close-btn {
    background: none;
    border: none;
    font-size: 24px;
    cursor: pointer;
    color: #999;
    padding: 0;
    width: 24px;
    height: 24px;
    display: flex;
    align-items: center;
    justify-content: center;
    transition: color 0.3s ease;
}

.close-btn:hover {
    color: #333;
}

.modal-body {
    padding: 24px;
}

.modal-footer {
    padding: 20px;
    border-top: 1px solid #eee;
    display: flex;
    justify-content: center;
    gap: 12px;
}

.form-item {
    margin-bottom: 20px;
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
    margin-left: 4px;
}

.level-selector {
    display: flex;
    flex-direction: column;
    gap: 10px;
    margin-bottom: 12px;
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

.help-text {
    font-size: 12px;
    color: #999;
    margin-top: 8px;
}

.cancel-btn {
    padding: 10px 24px;
    background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%);
    color: #495057;
    border: 1px solid #dee2e6;
    border-radius: 8px;
    font-size: 14px;
    font-weight: 500;
    cursor: pointer;
    transition: all 0.3s ease;
}

.cancel-btn:hover {
    background: linear-gradient(135deg, #e9ecef 0%, #f8f9fa 100%);
    border-color: #adb5bd;
    transform: translateY(-2px);
    box-shadow: 0 4px 8px rgba(0, 0, 0, 0.1);
}

.confirm-btn {
    padding: 10px 24px;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    border: none;
    border-radius: 8px;
    font-size: 14px;
    font-weight: 500;
    cursor: pointer;
    transition: all 0.3s ease;
}

.confirm-btn:hover {
    background: linear-gradient(135deg, #764ba2 0%, #667eea 100%);
    transform: translateY(-2px);
    box-shadow: 0 4px 12px rgba(102, 126, 234, 0.4);
}

.confirm-btn:disabled {
    opacity: 0.6;
    cursor: not-allowed;
    transform: none;
}

@keyframes fadeIn {
    from { opacity: 0; }
    to { opacity: 1; }
}

@keyframes slideIn {
    from {
        transform: translateY(-50px);
        opacity: 0;
    }
    to {
        transform: translateY(0);
        opacity: 1;
    }
}

/* Toast 通知样式 */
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
}

.progress-bar {
    height: 100%;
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
    from { width: 100%; }
    to { width: 0%; }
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

/* 确认弹窗样式 */
.confirm-modal .modal-body {
    padding: 30px;
    text-align: center;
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

.confirm-message {
    font-size: 16px;
    color: #333;
    margin: 0;
    line-height: 1.5;
    text-align: center;
}

.confirm-btn.danger {
    background: linear-gradient(135deg, #ef4444 0%, #dc2626 100%);
}

.confirm-btn.danger:hover {
    background: linear-gradient(135deg, #dc2626 0%, #ef4444 100%);
}

.confirm-btn.info {
    background: linear-gradient(135deg, #3b82f6 0%, #2563eb 100%);
}

.confirm-btn.info:hover {
    background: linear-gradient(135deg, #2563eb 0%, #3b82f6 100%);
}

@keyframes dangerPulse {
    0%, 100% { box-shadow: 0 0 0 0 rgba(239, 68, 68, 0.4); }
    50% { box-shadow: 0 0 0 12px rgba(239, 68, 68, 0); }
}

@keyframes infoPulse {
    0%, 100% { box-shadow: 0 0 0 0 rgba(59, 130, 246, 0.4); }
    50% { box-shadow: 0 0 0 12px rgba(59, 130, 246, 0); }
}
</style>
