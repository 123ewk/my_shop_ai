<template>
    <Teleport to="body">
        <Transition name="confirm">
            <div v-show="visible" class="confirm-overlay" @click.self="handleCancel">
                <div class="confirm-modal">
                    <div class="confirm-icon-wrapper" :class="iconType">
                        <div class="confirm-icon">
                            <svg v-if="iconType === 'danger'" width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                                <circle cx="12" cy="12" r="10"/>
                                <path d="M12 8v4M12 16h.01"/>
                            </svg>
                            <svg v-else-if="iconType === 'warning'" width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                                <path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"/>
                                <line x1="12" y1="9" x2="12" y2="13"/>
                                <line x1="12" y1="17" x2="12.01" y2="17"/>
                            </svg>
                            <svg v-else width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                                <circle cx="12" cy="12" r="10"/>
                                <path d="M9 12l2 2 4-4"/>
                            </svg>
                        </div>
                    </div>
                    <h3 class="confirm-title">{{ title }}</h3>
                    <p class="confirm-message">{{ message }}</p>
                    <div class="confirm-buttons">
                        <button class="confirm-btn cancel" @click="handleCancel" :disabled="loading">
                            {{ cancelText }}
                        </button>
                        <button 
                            class="confirm-btn" 
                            :class="iconType" 
                            @click="handleConfirm" 
                            :disabled="loading"
                        >
                            {{ loading ? '处理中...' : confirmText }}
                        </button>
                    </div>
                </div>
            </div>
        </Transition>
    </Teleport>
</template>

<script setup>
/**
 * ConfirmDialog 确认对话框组件
 * 用于删除、状态切换等需要用户确认的操作
 * 修复：使用 v-show 替代 v-if，配合 Teleport 解决 parentNode 错误
 */
const props = defineProps({
    visible: {
        type: Boolean,
        default: false
    },
    title: {
        type: String,
        default: '确认操作'
    },
    message: {
        type: String,
        default: ''
    },
    confirmText: {
        type: String,
        default: '确定'
    },
    cancelText: {
        type: String,
        default: '取消'
    },
    iconType: {
        type: String,
        default: 'danger',
        validator: (value) => ['danger', 'warning', 'info', 'success'].includes(value)
    },
    loading: {
        type: Boolean,
        default: false
    }
})

const emit = defineEmits(['update:visible', 'confirm', 'cancel'])

const handleCancel = () => {
    if (!props.loading) {
        emit('update:visible', false)
        emit('cancel')
    }
}

const handleConfirm = () => {
    if (!props.loading) {
        emit('confirm')
    }
}
</script>

<style scoped>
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
    box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.25);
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

.confirm-icon-wrapper.danger .confirm-icon {
    background: linear-gradient(135deg, #fff2f0 0%, #ffebe8 100%);
    box-shadow: 0 8px 24px rgba(255, 107, 107, 0.2);
    animation: dangerPulse 1.5s ease-in-out infinite;
}

.confirm-icon-wrapper.danger .confirm-icon svg {
    color: #ff6b6b;
}

.confirm-icon-wrapper.warning .confirm-icon {
    background: linear-gradient(135deg, #fff7e6 0%, #ffefd1 100%);
    box-shadow: 0 8px 24px rgba(250, 173, 20, 0.2);
}

.confirm-icon-wrapper.warning .confirm-icon svg {
    color: #fa8c16;
}

.confirm-icon-wrapper.info .confirm-icon {
    background: linear-gradient(135deg, #e6f7ff 0%, #d6f0ff 100%);
    box-shadow: 0 8px 24px rgba(24, 144, 255, 0.2);
}

.confirm-icon-wrapper.info .confirm-icon svg {
    color: #1890ff;
}

.confirm-icon-wrapper.success .confirm-icon {
    background: linear-gradient(135deg, #f6ffed 0%, #e6f7d9 100%);
    box-shadow: 0 8px 24px rgba(82, 196, 26, 0.2);
}

.confirm-icon-wrapper.success .confirm-icon svg {
    color: #52c41a;
}

@keyframes dangerPulse {
    0%, 100% { box-shadow: 0 8px 24px rgba(255, 107, 107, 0.2), 0 0 0 0 rgba(255, 107, 107, 0.4); }
    50% { box-shadow: 0 8px 24px rgba(255, 107, 107, 0.2), 0 0 0 16px rgba(255, 107, 107, 0); }
}

.confirm-title {
    font-size: 22px;
    font-weight: 700;
    color: #1a1a2e;
    margin: 0 0 12px 0;
}

.confirm-message {
    font-size: 14px;
    color: #6b7280;
    line-height: 1.7;
    margin: 0 0 32px 0;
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
    transition: all 0.3s ease;
    border: none;
    min-width: 120px;
}

.confirm-btn.cancel {
    background: #f5f5f5;
    color: #6b7280;
}

.confirm-btn.cancel:hover:not(:disabled) {
    background: #ebebeb;
    color: #374151;
    transform: translateY(-2px);
}

.confirm-btn.danger {
    background: linear-gradient(135deg, #ff6b6b 0%, #ee5a5a 100%);
    color: white;
    box-shadow: 0 4px 14px rgba(255, 107, 107, 0.35);
}

.confirm-btn.danger:hover:not(:disabled) {
    transform: translateY(-2px);
    box-shadow: 0 6px 20px rgba(255, 107, 107, 0.45);
}

.confirm-btn.warning {
    background: linear-gradient(135deg, #faad14 0%, #d48806 100%);
    color: white;
    box-shadow: 0 4px 14px rgba(250, 173, 20, 0.35);
}

.confirm-btn.warning:hover:not(:disabled) {
    transform: translateY(-2px);
    box-shadow: 0 6px 20px rgba(250, 173, 20, 0.45);
}

.confirm-btn.info {
    background: linear-gradient(135deg, #1890ff 0%, #096dd9 100%);
    color: white;
    box-shadow: 0 4px 14px rgba(24, 144, 255, 0.35);
}

.confirm-btn.info:hover:not(:disabled) {
    transform: translateY(-2px);
    box-shadow: 0 6px 20px rgba(24, 144, 255, 0.45);
}

.confirm-btn.success {
    background: linear-gradient(135deg, #52c41a 0%, #389e0d 100%);
    color: white;
    box-shadow: 0 4px 14px rgba(82, 196, 26, 0.35);
}

.confirm-btn.success:hover:not(:disabled) {
    transform: translateY(-2px);
    box-shadow: 0 6px 20px rgba(82, 196, 26, 0.45);
}

.confirm-btn:disabled {
    opacity: 0.6;
    cursor: not-allowed;
}

.confirm-enter-active {
    animation: confirmIn 0.4s cubic-bezier(0.34, 1.56, 0.64, 1);
}

.confirm-leave-active {
    animation: confirmOut 0.3s ease-in;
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
</style>
