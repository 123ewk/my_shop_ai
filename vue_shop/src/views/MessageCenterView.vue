<template>
    <div class="message-center-container">
        <div class="page-header">
            <h2 class="page-title">
                <span class="title-icon">
                    <svg viewBox="0 0 24 24" width="28" height="28" stroke="currentColor" stroke-width="2" fill="none">
                        <path d="M18 8A6 6 0 0 0 6 8c0 7-3 9-3 9h18s-3-2-3-9"></path>
                        <path d="M13.73 21a2 2 0 0 1-3.46 0"></path>
                    </svg>
                </span>
                消息中心
            </h2>
            <div class="unread-badge" v-if="totalUnread > 0">
                <span class="badge-count">{{ totalUnread }}</span>
                <span class="badge-text">条待处理消息</span>
            </div>
        </div>

        <div class="tabs-container">
            <div class="tabs">
                <div 
                    class="tab-item" 
                    :class="{ active: activeTab === 'invitations' }"
                    @click="activeTab = 'invitations'"
                >
                    <span class="tab-text">收到的邀请</span>
                    <span class="tab-badge" v-if="pendingInvitations > 0">{{ pendingInvitations }}</span>
                </div>
                <div 
                    class="tab-item" 
                    :class="{ active: activeTab === 'applications' }"
                    @click="activeTab = 'applications'"
                >
                    <span class="tab-text">收到的申请</span>
                    <span class="tab-badge" v-if="pendingApplications > 0">{{ pendingApplications }}</span>
                </div>
                <div 
                    class="tab-item" 
                    :class="{ active: activeTab === 'sent_invitations' }"
                    @click="activeTab = 'sent_invitations'"
                >
                    <span class="tab-text">发出的邀请</span>
                </div>
                <div 
                    class="tab-item" 
                    :class="{ active: activeTab === 'sent_applications' }"
                    @click="activeTab = 'sent_applications'"
                >
                    <span class="tab-text">发出的申请</span>
                </div>
            </div>

            <div class="tab-content">
                <div v-if="loading" class="loading-state">
                    <div class="spinner"></div>
                    <p>加载中...</p>
                </div>

                <div v-else-if="activeTab === 'invitations'" class="tab-panel">
                    <div v-if="receivedInvitations.length === 0" class="empty-state">
                        <div class="empty-icon">
                            <svg viewBox="0 0 24 24" width="64" height="64" stroke="currentColor" stroke-width="1.5" fill="none">
                                <path d="M22 17.66l-4.25-4.25-1.41 1.41L19.88 18.4 5 18.4 5 16.9l14.88-.01-3.54-3.53 1.41-1.41z"></path>
                            </svg>
                        </div>
                        <p class="empty-text">暂无收到的邀请</p>
                        <p class="empty-hint">当有人邀请您加入团队时，会在这里显示</p>
                    </div>
                    <div v-else class="message-list">
                        <div 
                            v-for="invite in receivedInvitations" 
                            :key="invite.id" 
                            class="message-card"
                            :class="{ 'is-pending': invite.status === 0 }"
                        >
                            <div class="message-header">
                                <div class="message-icon invitation-icon">
                                    <svg viewBox="0 0 24 24" width="24" height="24" stroke="currentColor" stroke-width="2" fill="none">
                                        <path d="M16 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"></path>
                                        <circle cx="8.5" cy="7" r="4"></circle>
                                        <line x1="20" y1="8" x2="20" y2="14"></line>
                                        <line x1="23" y1="11" x2="17" y2="11"></line>
                                    </svg>
                                </div>
                                <div class="message-info">
                                    <h4 class="message-title">
                                        <span class="inviter-name">{{ invite.inviter_nick_name || invite.inviter_name }}</span>
                                        邀请您加入团队
                                        <span class="team-name">{{ invite.team_name }}</span>
                                    </h4>
                                    <p class="message-meta">
                                        <span class="meta-item">
                                            <svg viewBox="0 0 24 24" width="14" height="14" stroke="currentColor" stroke-width="2" fill="none">
                                                <circle cx="12" cy="12" r="10"></circle>
                                                <polyline points="12 6 12 12 16 14"></polyline>
                                            </svg>
                                            {{ invite.create_time }}
                                        </span>
                                        <span class="meta-divider">|</span>
                                        <span class="meta-item">
                                            <svg viewBox="0 0 24 24" width="14" height="14" stroke="currentColor" stroke-width="2" fill="none">
                                                <polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"></polygon>
                                            </svg>
                                            权限等级: Lv.{{ invite.invite_level }}
                                        </span>
                                    </p>
                                </div>
                                <div class="status-badge" :class="getStatusClass(invite.status)">
                                    {{ getStatusText(invite.status) }}
                                </div>
                            </div>
                            <div v-if="invite.message" class="message-content">
                                <p class="message-text">{{ invite.message }}</p>
                            </div>
                            <div v-if="invite.status === 0" class="message-actions">
                                <button class="btn btn-success" @click="handleInvitationRespond(invite.id, 1)">
                                    <svg viewBox="0 0 24 24" width="16" height="16" stroke="currentColor" stroke-width="2" fill="none">
                                        <polyline points="20 6 9 17 4 12"></polyline>
                                    </svg>
                                    接受邀请
                                </button>
                                <button class="btn btn-danger" @click="handleInvitationRespond(invite.id, 2)">
                                    <svg viewBox="0 0 24 24" width="16" height="16" stroke="currentColor" stroke-width="2" fill="none">
                                        <line x1="18" y1="6" x2="6" y2="18"></line>
                                        <line x1="6" y1="6" x2="18" y2="18"></line>
                                    </svg>
                                    拒绝
                                </button>
                            </div>
                        </div>
                    </div>
                </div>

                <div v-else-if="activeTab === 'applications'" class="tab-panel">
                    <div v-if="receivedApplications.length === 0" class="empty-state">
                        <div class="empty-icon">
                            <svg viewBox="0 0 24 24" width="64" height="64" stroke="currentColor" stroke-width="1.5" fill="none">
                                <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path>
                                <polyline points="14 2 14 8 20 8"></polyline>
                                <line x1="16" y1="13" x2="8" y2="13"></line>
                                <line x1="16" y1="17" x2="8" y2="17"></line>
                                <polyline points="10 9 9 9 8 9"></polyline>
                            </svg>
                        </div>
                        <p class="empty-text">暂无收到的申请</p>
                        <p class="empty-hint">当有人申请加入您的团队时，会在这里显示</p>
                    </div>
                    <div v-else class="message-list">
                        <div 
                            v-for="application in receivedApplications" 
                            :key="application.id" 
                            class="message-card"
                            :class="{ 'is-pending': application.status === 0 }"
                        >
                            <div class="message-header">
                                <div class="message-icon application-icon">
                                    <svg viewBox="0 0 24 24" width="24" height="24" stroke="currentColor" stroke-width="2" fill="none">
                                        <path d="M16 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"></path>
                                        <circle cx="8.5" cy="7" r="4"></circle>
                                        <line x1="18" y1="8" x2="23" y2="13"></line>
                                        <line x1="23" y1="8" x2="18" y2="13"></line>
                                    </svg>
                                </div>
                                <div class="message-info">
                                    <h4 class="message-title">
                                        <span class="applicant-name">{{ application.inviter_nick_name || application.inviter_name }}</span>
                                        申请加入您的团队
                                        <span class="team-name">{{ application.team_name }}</span>
                                    </h4>
                                    <p class="message-meta">
                                        <span class="meta-item">
                                            <svg viewBox="0 0 24 24" width="14" height="14" stroke="currentColor" stroke-width="2" fill="none">
                                                <circle cx="12" cy="12" r="10"></circle>
                                                <polyline points="12 6 12 12 16 14"></polyline>
                                            </svg>
                                            {{ application.create_time }}
                                        </span>
                                        <span class="meta-divider">|</span>
                                        <span class="meta-item">
                                            <svg viewBox="0 0 24 24" width="14" height="14" stroke="currentColor" stroke-width="2" fill="none">
                                                <polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"></polygon>
                                            </svg>
                                            期望等级: Lv.{{ application.invite_level }}
                                        </span>
                                    </p>
                                </div>
                                <div class="status-badge" :class="getStatusClass(application.status)">
                                    {{ getStatusText(application.status) }}
                                </div>
                            </div>
                            <div v-if="application.message" class="message-content">
                                <p class="message-text">{{ application.message }}</p>
                            </div>
                            <div v-if="application.status === 0" class="message-actions">
                                <button class="btn btn-success" @click="openLevelModal(application)">
                                    <svg viewBox="0 0 24 24" width="16" height="16" stroke="currentColor" stroke-width="2" fill="none">
                                        <polyline points="20 6 9 17 4 12"></polyline>
                                    </svg>
                                    同意申请
                                </button>
                                <button class="btn btn-danger" @click="handleApplicationRespond(application.id, 2)">
                                    <svg viewBox="0 0 24 24" width="16" height="16" stroke="currentColor" stroke-width="2" fill="none">
                                        <line x1="18" y1="6" x2="6" y2="18"></line>
                                        <line x1="6" y1="6" x2="18" y2="18"></line>
                                    </svg>
                                    拒绝
                                </button>
                            </div>
                        </div>
                    </div>
                </div>

                <div v-else-if="activeTab === 'sent_invitations'" class="tab-panel">
                    <div v-if="sentInvitations.length === 0" class="empty-state">
                        <div class="empty-icon">
                            <svg viewBox="0 0 24 24" width="64" height="64" stroke="currentColor" stroke-width="1.5" fill="none">
                                <line x1="22" y1="2" x2="11" y2="13"></line>
                                <polygon points="22 2 15 22 11 13 2 9 22 2"></polygon>
                            </svg>
                        </div>
                        <p class="empty-text">暂无发出的邀请</p>
                        <p class="empty-hint">您邀请他人加入团队后，会在这里显示</p>
                    </div>
                    <div v-else class="message-list">
                        <div 
                            v-for="invite in sentInvitations" 
                            :key="invite.id" 
                            class="message-card"
                        >
                            <div class="message-header">
                                <div class="message-icon sent-icon">
                                    <svg viewBox="0 0 24 24" width="24" height="24" stroke="currentColor" stroke-width="2" fill="none">
                                        <line x1="22" y1="2" x2="11" y2="13"></line>
                                        <polygon points="22 2 15 22 11 13 2 9 22 2"></polygon>
                                    </svg>
                                </div>
                                <div class="message-info">
                                    <h4 class="message-title">
                                        您邀请
                                        <span class="user-name">{{ invite.invitee_nick_name || invite.invitee_name }}</span>
                                        加入团队
                                        <span class="team-name">{{ invite.team_name }}</span>
                                    </h4>
                                    <p class="message-meta">
                                        <span class="meta-item">
                                            <svg viewBox="0 0 24 24" width="14" height="14" stroke="currentColor" stroke-width="2" fill="none">
                                                <circle cx="12" cy="12" r="10"></circle>
                                                <polyline points="12 6 12 12 16 14"></polyline>
                                            </svg>
                                            {{ invite.create_time }}
                                        </span>
                                    </p>
                                </div>
                                <div class="status-badge" :class="getStatusClass(invite.status)">
                                    {{ getStatusText(invite.status) }}
                                </div>
                            </div>
                            <div v-if="invite.message" class="message-content">
                                <p class="message-text">{{ invite.message }}</p>
                            </div>
                        </div>
                    </div>
                </div>

                <div v-else-if="activeTab === 'sent_applications'" class="tab-panel">
                    <div v-if="sentApplications.length === 0" class="empty-state">
                        <div class="empty-icon">
                            <svg viewBox="0 0 24 24" width="64" height="64" stroke="currentColor" stroke-width="1.5" fill="none">
                                <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path>
                                <polyline points="14 2 14 8 20 8"></polyline>
                            </svg>
                        </div>
                        <p class="empty-text">暂无发出的申请</p>
                        <p class="empty-hint">您申请加入团队后，会在这里显示</p>
                    </div>
                    <div v-else class="message-list">
                        <div 
                            v-for="application in sentApplications" 
                            :key="application.id" 
                            class="message-card"
                        >
                            <div class="message-header">
                                <div class="message-icon sent-icon">
                                    <svg viewBox="0 0 24 24" width="24" height="24" stroke="currentColor" stroke-width="2" fill="none">
                                        <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path>
                                        <polyline points="14 2 14 8 20 8"></polyline>
                                    </svg>
                                </div>
                                <div class="message-info">
                                    <h4 class="message-title">
                                        您申请加入
                                        <span class="team-name">{{ application.team_name }}</span>
                                    </h4>
                                    <p class="message-meta">
                                        <span class="meta-item">
                                            <svg viewBox="0 0 24 24" width="14" height="14" stroke="currentColor" stroke-width="2" fill="none">
                                                <circle cx="12" cy="12" r="10"></circle>
                                                <polyline points="12 6 12 12 16 14"></polyline>
                                            </svg>
                                            {{ application.create_time }}
                                        </span>
                                    </p>
                                </div>
                                <div class="status-badge" :class="getStatusClass(application.status)">
                                    {{ getStatusText(application.status) }}
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { getMyInvites, respondToInvite, getPendingInviteCount } from '../api/index'

const loading = ref(false)
const activeTab = ref('applications')

// 数据
const receivedInvitations = ref([])
const receivedApplications = ref([])
const sentInvitations = ref([])
const sentApplications = ref([])

// 计算未读数量
const pendingInvitations = computed(() => {
    return receivedInvitations.value.filter(i => i.status === 0).length
})

const pendingApplications = computed(() => {
    return receivedApplications.value.filter(i => i.status === 0).length
})

const totalUnread = computed(() => {
    return pendingInvitations.value + pendingApplications.value
})

// 获取数据
const fetchData = async () => {
    loading.value = true
    try {
        // 获取收到的邀请
        const invitesRes = await getMyInvites('received')
        if (invitesRes.data && invitesRes.data.data) {
            receivedInvitations.value = invitesRes.data.data.invites || []
        }
        
        // 获取发出的邀请
        const sentInvitesRes = await getMyInvites('sent')
        if (sentInvitesRes.data && sentInvitesRes.data.data) {
            sentInvitations.value = sentInvitesRes.data.data.invites || []
        }
        
        // 获取收到的申请（从收到的邀请中筛选 invite_type=2）
        receivedApplications.value = receivedInvitations.value.filter(i => i.invite_type === 2)
        receivedInvitations.value = receivedInvitations.value.filter(i => i.invite_type === 1)
        
        // 获取发出的申请（从发出的邀请中筛选 invite_type=2）
        sentApplications.value = sentInvitations.value.filter(i => i.invite_type === 2)
        sentInvitations.value = sentInvitations.value.filter(i => i.invite_type === 1)
    } catch (error) {
        console.error('获取数据失败:', error)
    } finally {
        loading.value = false
    }
}

// 处理邀请响应
const handleInvitationRespond = async (inviteId, status) => {
    try {
        await respondToInvite(inviteId, { status })
        // 刷新数据
        await fetchData()
        // 触发全局刷新事件，通知 LayoutView 更新徽章
        window.dispatchEvent(new CustomEvent('refreshUnreadCount'))
    } catch (error) {
        console.error('处理邀请失败:', error)
    }
}

// 打开权限等级选择框
const openLevelModal = (application) => {
    const finalLevel = prompt('请输入授予的权限等级 (0-3):', '1')
    if (finalLevel !== null) {
        handleApplicationRespond(application.id, 1, parseInt(finalLevel))
    }
}

// 处理申请响应
const handleApplicationRespond = async (inviteId, status, finalLevel = 1) => {
    try {
        await respondToInvite(inviteId, { status, final_level: finalLevel })
        // 刷新数据
        await fetchData()
        // 触发全局刷新事件，通知 LayoutView 更新徽章
        window.dispatchEvent(new CustomEvent('refreshUnreadCount'))
    } catch (error) {
        console.error('处理申请失败:', error)
    }
}

// 获取状态样式类
const getStatusClass = (status) => {
    const statusMap = {
        0: 'status-pending',
        1: 'status-success',
        2: 'status-danger'
    }
    return statusMap[status] || ''
}

// 获取状态文本
const getStatusText = (status) => {
    const textMap = {
        0: '待处理',
        1: '已同意',
        2: '已拒绝'
    }
    return textMap[status] || '未知'
}

onMounted(() => {
    fetchData()
})
</script>

<style scoped>
/* 样式保持不变 */
</style>