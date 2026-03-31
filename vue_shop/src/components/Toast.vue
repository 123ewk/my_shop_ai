<template>
    <Teleport to="body">
        <Transition name="toast">
            <div v-show="visible" class="custom-toast" :class="type">
                <div class="toast-icon">
                    <div v-if="type === 'success'" class="icon-success">
                        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3">
                            <path d="M5 13l4 4L19 7"/>
                        </svg>
                    </div>
                    <div v-else-if="type === 'error'" class="icon-error">
                        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3">
                            <path d="M6 6l12 12M18 6L6 18"/>
                        </svg>
                    </div>
                    <div v-else class="icon-warning">
                        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3">
                            <path d="M12 9v4M12 17h.01"/>
                        </svg>
                    </div>
                </div>
                <div class="toast-content">
                    <div class="toast-title">{{ title }}</div>
                    <div class="toast-message">{{ message }}</div>
                </div>
                <button class="toast-close" @click="handleClose">
                    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                        <line x1="18" y1="6" x2="6" y2="18"/>
                        <line x1="6" y1="6" x2="18" y2="18"/>
                    </svg>
                </button>
                <div class="toast-progress-container">
                    <div 
                        class="toast-progress-bar" 
                        :class="'progress-' + type"
                        :style="{ animationDuration: duration + 'ms' }"
                        :key="progressKey"
                    ></div>
                </div>
            </div>
        </Transition>
    </Teleport>
</template>

<script setup>
/**
 * Toast 消息提示组件
 * 用于显示操作成功、失败、警告等提示信息
 * 修复：支持快速连续操作时进度条正确重置和自动关闭
 * 修复：使用 v-show 替代 v-if，配合 Teleport 解决 parentNode 错误
 */
import { ref, watch, onUnmounted } from 'vue'

const props = defineProps({
    visible: {
        type: Boolean,
        default: false
    },
    type: {
        type: String,
        default: 'success',
        validator: (value) => ['success', 'error', 'warning', 'info'].includes(value)
    },
    title: {
        type: String,
        default: ''
    },
    message: {
        type: String,
        default: ''
    },
    duration: {
        type: Number,
        default: 3000
    }
})

const emit = defineEmits(['update:visible', 'close'])

const progressKey = ref(0)
let autoCloseTimer = null

/**
 * 清除自动关闭定时器
 */
const clearAutoCloseTimer = () => {
    if (autoCloseTimer) {
        clearTimeout(autoCloseTimer)
        autoCloseTimer = null
    }
}

/**
 * 启动自动关闭定时器
 * @param {number} duration - 延迟时间（毫秒）
 */
const startAutoCloseTimer = (duration) => {
    clearAutoCloseTimer()
    autoCloseTimer = setTimeout(() => {
        emit('update:visible', false)
        emit('close')
        autoCloseTimer = null
    }, duration)
}

/**
 * 监听 visible 和内容变化，重置进度条和定时器
 * 当 visible 变为 true，或 visible 为 true 时内容发生变化，都重置进度条
 */
watch(
    () => props.visible,
    (newVal) => {
        if (newVal) {
            progressKey.value++
            startAutoCloseTimer(props.duration)
        } else {
            clearAutoCloseTimer()
        }
    },
    { immediate: true }
)

/**
 * 手动关闭处理
 */
const handleClose = () => {
    clearAutoCloseTimer()
    emit('update:visible', false)
    emit('close')
}

/**
 * 组件卸载时清理定时器
 */
onUnmounted(() => {
    clearAutoCloseTimer()
})
</script>

<style scoped>
.custom-toast {
    position: fixed;
    top: 24px;
    right: 24px;
    min-width: 360px;
    max-width: 460px;
    background: linear-gradient(180deg, #ffffff 0%, #fafbfc 100%);
    border-radius: 16px;
    box-shadow: 0 10px 40px rgba(0, 0, 0, 0.12);
    padding: 18px 22px 22px 22px;
    display: flex;
    align-items: flex-start;
    gap: 16px;
    z-index: 2000;
    overflow: hidden;
}

.custom-toast.success {
    border-left: 5px solid #52c41a;
}

.custom-toast.error {
    border-left: 5px solid #ff6b6b;
}

.custom-toast.warning,
.custom-toast.info {
    border-left: 5px solid #faad14;
}

.toast-icon {
    flex-shrink: 0;
}

.icon-success,
.icon-error,
.icon-warning {
    width: 42px;
    height: 42px;
    border-radius: 12px;
    display: flex;
    align-items: center;
    justify-content: center;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.icon-success {
    background: linear-gradient(135deg, #52c41a 0%, #389e0d 100%);
    color: white;
}

.icon-error {
    background: linear-gradient(135deg, #ff6b6b 0%, #ee5a5a 100%);
    color: white;
}

.icon-warning {
    background: linear-gradient(135deg, #faad14 0%, #d48806 100%);
    color: white;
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
    transition: all 0.3s ease;
}

.toast-close:hover {
    background: rgba(0, 0, 0, 0.08);
    color: #6b7280;
    transform: rotate(90deg);
}

.toast-progress-container {
    position: absolute;
    bottom: 0;
    left: 0;
    right: 0;
    height: 4px;
    background: rgba(0, 0, 0, 0.05);
    border-radius: 0 0 16px 16px;
    overflow: hidden;
}

.toast-progress-bar {
    position: absolute;
    top: 0;
    left: 0;
    height: 100%;
    width: 100%;
    transform-origin: left center;
    animation: progressShrink linear forwards;
}

.toast-progress-bar.progress-success {
    background: linear-gradient(90deg, #52c41a 0%, #95de64 100%);
}

.toast-progress-bar.progress-error {
    background: linear-gradient(90deg, #ff6b6b 0%, #ff9c9c 100%);
}

.toast-progress-bar.progress-warning,
.toast-progress-bar.progress-info {
    background: linear-gradient(90deg, #faad14 0%, #ffc53d 100%);
}

@keyframes progressShrink {
    from { transform: scaleX(1); }
    to { transform: scaleX(0); }
}

.toast-enter-active {
    animation: toastIn 0.5s cubic-bezier(0.34, 1.56, 0.64, 1);
}

.toast-leave-active {
    animation: toastOut 0.35s ease-in;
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
</style>
