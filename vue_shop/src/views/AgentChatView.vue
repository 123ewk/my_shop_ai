<template>
    <div class="agent-chat-container">
        <!-- 头部 -->
        <div class="chat-header">
            <div class="header-info">
                <div class="header-avatar">
                    <svg viewBox="0 0 24 24" width="24" height="24" stroke="currentColor" stroke-width="2" fill="none">
                        <rect x="3" y="11" width="18" height="11" rx="2" ry="2"></rect>
                        <path d="M7 11V7a5 5 0 0 1 10 0v4"></path>
                    </svg>
                </div>
                <div>
                    <h2 class="header-title">AI 智能助手</h2>
                    <p class="header-subtitle">可查询数据库、数据分析、联网搜索</p>
                </div>
            </div>
            <button class="clear-btn" @click="clearConversation" title="清空对话">
                <svg viewBox="0 0 24 24" width="18" height="18" stroke="currentColor" stroke-width="2" fill="none">
                    <polyline points="3 6 5 6 21 6"></polyline>
                    <path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"></path>
                </svg>
                清空对话
            </button>
        </div>

        <!-- 消息列表 -->
        <div class="message-list" ref="messageListRef">
            <!-- 空状态提示 -->
            <div v-if="messages.length === 0" class="empty-state">
                <div class="empty-icon">
                    <svg viewBox="0 0 24 24" width="64" height="64" stroke="currentColor" stroke-width="1.5" fill="none">
                        <rect x="3" y="11" width="18" height="11" rx="2" ry="2"></rect>
                        <path d="M7 11V7a5 5 0 0 1 10 0v4"></path>
                    </svg>
                </div>
                <p class="empty-title">有什么可以帮助你的？</p>
                <p class="empty-desc">试试以下问题：</p>
                <div class="suggestion-list">
                    <div class="suggestion-item" @click="sendSuggestion('列出所有商品分类')">
                        <span class="suggestion-icon">📋</span>
                        <span>列出所有商品分类</span>
                    </div>
                    <div class="suggestion-item" @click="sendSuggestion('各分类商品数量占比分析')">
                        <span class="suggestion-icon">📊</span>
                        <span>各分类商品数量占比分析</span>
                    </div>
                    <div class="suggestion-item" @click="sendSuggestion('Python 3.12 有哪些新特性')">
                        <span class="suggestion-icon">🔍</span>
                        <span>Python 3.12 新特性</span>
                    </div>
                </div>
            </div>

            <!-- 消息气泡 -->
            <div
                v-for="(msg, index) in messages"
                :key="index"
                class="message-item"
                :class="msg.role === 'user' ? 'user-message' : 'agent-message'"
            >
                <div class="message-avatar">
                    <img v-if="msg.role === 'user'" :src="userAvatar" alt="user" class="avatar-img">
                    <div v-else class="agent-avatar-icon">
                        <svg viewBox="0 0 24 24" width="20" height="20" stroke="currentColor" stroke-width="2" fill="none">
                            <rect x="3" y="11" width="18" height="11" rx="2" ry="2"></rect>
                            <path d="M7 11V7a5 5 0 0 1 10 0v4"></path>
                        </svg>
                    </div>
                </div>
                <div class="message-bubble" :class="{ 'has-error': msg.isError }">
                    <!-- 工具调用进度 -->
                    <div v-if="msg.toolCalls && msg.toolCalls.length > 0" class="tool-calls-list">
                        <div
                            v-for="(tc, i) in msg.toolCalls"
                            :key="i"
                            class="tool-call-item"
                            :class="{ 'tool-running': tc.status === 'loading', 'tool-done': tc.status === 'done' }"
                        >
                            <span class="tool-indicator">
                                <span v-if="tc.status === 'loading'" class="tool-spinner"></span>
                                <span v-else class="tool-check">&#10003;</span>
                            </span>
                            <span class="tool-name">{{ tc.tool }}</span>
                            <span v-if="tc.summary" class="tool-summary">{{ tc.summary }}</span>
                        </div>
                    </div>
                    <div
                        class="message-content"
                        :class="{ 'markdown-body': msg.role === 'agent' }"
                        v-html="msg.role === 'agent' ? renderMarkdown(msg.content) : renderContent(msg.content)"
                    ></div>
                    <div class="message-time">{{ msg.time }}</div>
                </div>
            </div>

            <!-- 加载中 -->
            <div v-if="isLoading" class="message-item agent-message">
                <div class="message-avatar">
                    <div class="agent-avatar-icon">
                        <svg viewBox="0 0 24 24" width="20" height="20" stroke="currentColor" stroke-width="2" fill="none">
                            <rect x="3" y="11" width="18" height="11" rx="2" ry="2"></rect>
                            <path d="M7 11V7a5 5 0 0 1 10 0v4"></path>
                        </svg>
                    </div>
                </div>
                <div class="message-bubble thinking-bubble">
                    <div class="thinking-dots">
                        <span class="dot"></span>
                        <span class="dot"></span>
                        <span class="dot"></span>
                    </div>
                </div>
            </div>
        </div>

        <!-- 输入区域 -->
        <div class="input-area">
            <div class="input-wrapper">
                <textarea
                    ref="inputRef"
                    v-model="inputText"
                    class="chat-input"
                    placeholder="输入你的问题，Enter 发送，Shift+Enter 换行"
                    @keydown="handleKeydown"
                    :disabled="isLoading"
                    rows="1"
                ></textarea>
                <button
                    class="send-btn"
                    :class="{ 'has-text': inputText.trim() }"
                    @click="sendMessage"
                    :disabled="!inputText.trim() || isLoading"
                >
                    <svg v-if="!isLoading" viewBox="0 0 24 24" width="20" height="20" stroke="currentColor" stroke-width="2" fill="none">
                        <line x1="22" y1="2" x2="11" y2="13"></line>
                        <polygon points="22 2 15 22 11 13 2 9 22 2"></polygon>
                    </svg>
                    <span v-else class="sending-text">...</span>
                </button>
            </div>
            <p class="input-hint">Agent 会自动识别意图：查数据库 / 数据分析 / 联网搜索</p>
        </div>
    </div>
</template>

<script setup>
import { ref, onMounted, nextTick, computed, watch } from 'vue'
import { useStore } from 'vuex'
import { agentChat } from '../api/index'
import base from '../api/base'
import { marked } from 'marked'

// 配置 marked — 禁止原始 HTML 防止 XSS
marked.setOptions({
    breaks: true,
    gfm: true,
})

// 覆盖 renderer 让所有 HTML 被转义（不使用原始 HTML）
const originalHtmlRenderer = new marked.Renderer()
originalHtmlRenderer.html = ({ text }) => `&lt;${text}&gt;`
marked.use({ renderer: originalHtmlRenderer })

const store = useStore()
const messageListRef = ref(null)
const inputRef = ref(null)
const inputText = ref('')
const isLoading = ref(false)
const messages = ref([])

const user = computed(() => store.getters.user)

const userAvatar = computed(() => {
    if (user.value?.avatar) return user.value.avatar
    return null
})

/** 格式化时间 */
const formatTime = () => {
    const now = new Date()
    const h = String(now.getHours()).padStart(2, '0')
    const m = String(now.getMinutes()).padStart(2, '0')
    return `${h}:${m}`
}

/** 滚动到底部 */
const scrollToBottom = async () => {
    await nextTick()
    if (messageListRef.value) {
        messageListRef.value.scrollTop = messageListRef.value.scrollHeight
    }
}

/** 自动调整 textarea 高度 */
const autoResizeTextarea = () => {
    const el = inputRef.value
    if (el) {
        el.style.height = 'auto'
        el.style.height = Math.min(el.scrollHeight, 150) + 'px'
    }
}

/** 渲染内容：将纯文本中的 URL 转为链接，换行转为 br（用户消息） */
const renderContent = (text) => {
    if (!text) return ''
    let html = text
        .replace(/&/g, '&amp;')
        .replace(/</g, '&lt;')
        .replace(/>/g, '&gt;')
        .replace(/\n/g, '<br>')
    // URL 转链接
    html = html.replace(
        /(https?:\/\/[^\s<]+)/g,
        '<a href="$1" target="_blank" rel="noopener noreferrer" class="msg-link">$1</a>'
    )
    return html
}

/** 渲染 Agent 回答：markdown → HTML */
const renderMarkdown = (text) => {
    if (!text) return ''
    try {
        return marked.parse(text, { async: false })
    } catch (e) {
        // marked 解析失败时回退到纯文本
        return renderContent(text)
    }
}

/** 处理 SSE 流式事件 */
const handleStreamEvent = (event, msg) => {
    switch (event.type) {
        case 'thinking':
            msg.content += event.content
            break
        case 'tool_start':
            if (!msg.toolCalls) msg.toolCalls = []
            msg.toolCalls.push({
                tool: event.tool,
                args: event.args || '',
                status: 'loading',
                summary: '',
            })
            break
        case 'tool_result':
            if (msg.toolCalls && msg.toolCalls.length > 0) {
                const last = msg.toolCalls[msg.toolCalls.length - 1]
                last.status = 'done'
                last.summary = event.summary || ''
            }
            break
        case 'done':
            msg.isStreaming = false
            break
    }
}

/** 发送消息 — 优先用 SSE 流式，失败降级到非流式 */
const sendMessage = async () => {
    const text = inputText.value.trim()
    if (!text || isLoading.value) return

    messages.value.push({
        role: 'user',
        content: text,
        time: formatTime(),
    })
    inputText.value = ''
    autoResizeTextarea()
    scrollToBottom()

    // 创建 Agent 消息占位
    const agentMsg = {
        role: 'agent',
        content: '',
        time: formatTime(),
        isStreaming: true,
        toolCalls: [],
    }
    messages.value.push(agentMsg)
    isLoading.value = true

    // 非流式降级函数
    const fallbackToNormal = async () => {
        messages.value.pop() // 移除流式占位
        try {
            const res = await agentChat({ question: text })
            const answer = res?.data?.answer || '抱歉，没有获取到回答。'
            messages.value.push({
                role: 'agent',
                content: answer,
                time: formatTime(),
            })
        } catch (error) {
            messages.value.push({
                role: 'agent',
                content: `请求出错：${error.message || '请重试'}`,
                time: formatTime(),
                isError: true,
            })
        }
    }

    try {
        const response = await fetch(`${base.baseURL}${base.agentChatStream}`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ question: text }),
        })

        if (!response.ok || !response.body) {
            await fallbackToNormal()
            return
        }

        const reader = response.body.getReader()
        const decoder = new TextDecoder()
        let buffer = ''

        while (true) {
            const { done, value } = await reader.read()
            if (done) break

            buffer += decoder.decode(value, { stream: true })
            const lines = buffer.split('\n')
            buffer = lines.pop() || ''

            for (const line of lines) {
                if (line.startsWith('data: ')) {
                    try {
                        const event = JSON.parse(line.slice(6))
                        handleStreamEvent(event, agentMsg)
                    } catch (e) {
                        // 忽略解析错误
                    }
                }
            }
            await nextTick()
            scrollToBottom()
        }

        // 处理剩余 buffer
        if (buffer.startsWith('data: ')) {
            try {
                const event = JSON.parse(buffer.slice(6))
                handleStreamEvent(event, agentMsg)
            } catch (e) { /* ignore */ }
        }

        agentMsg.isStreaming = false
    } catch (error) {
        // 流式失败，降级到非流式
        await fallbackToNormal()
    } finally {
        isLoading.value = false
        await nextTick()
        scrollToBottom()
    }
}

/** 快捷键：Enter 发送，Shift+Enter 换行 */
const handleKeydown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault()
        sendMessage()
    }
    autoResizeTextarea()
}

/** 点击建议问题 */
const sendSuggestion = (text) => {
    inputText.value = text
    autoResizeTextarea()
    sendMessage()
}

/** 清空对话 */
const clearConversation = () => {
    if (messages.value.length === 0) return
    messages.value = []
    nextTick(() => scrollToBottom())
}

onMounted(() => {
    scrollToBottom()
    if (inputRef.value) inputRef.value.focus()
})
</script>

<style scoped>
.agent-chat-container {
    display: flex;
    flex-direction: column;
    height: 100%;
    background: #f5f7fa;
    font-family: 'Microsoft YaHei', sans-serif;
}

/* ── 头部 ── */
.chat-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 16px 24px;
    background: #fff;
    border-bottom: 1px solid #e8ecf0;
    flex-shrink: 0;
}

.header-info {
    display: flex;
    align-items: center;
    gap: 12px;
}

.header-avatar {
    width: 42px;
    height: 42px;
    border-radius: 10px;
    background: linear-gradient(135deg, #667eea, #764ba2);
    display: flex;
    align-items: center;
    justify-content: center;
    color: #fff;
    flex-shrink: 0;
}

.header-title {
    margin: 0;
    font-size: 16px;
    font-weight: 600;
    color: #1a2332;
}

.header-subtitle {
    margin: 2px 0 0;
    font-size: 12px;
    color: #8e99ab;
}

.clear-btn {
    display: flex;
    align-items: center;
    gap: 6px;
    padding: 8px 16px;
    border: 1px solid #e0e4ea;
    border-radius: 8px;
    background: #fff;
    color: #666;
    font-size: 13px;
    cursor: pointer;
    transition: all 0.2s;
}
.clear-btn:hover {
    border-color: #ff6b6b;
    color: #ff6b6b;
    background: #fff5f5;
}

/* ── 消息列表 ── */
.message-list {
    flex: 1;
    overflow-y: auto;
    padding: 20px 24px;
    display: flex;
    flex-direction: column;
    gap: 16px;
}

.message-list::-webkit-scrollbar {
    width: 6px;
}
.message-list::-webkit-scrollbar-track {
    background: transparent;
}
.message-list::-webkit-scrollbar-thumb {
    background: #d0d5de;
    border-radius: 3px;
}

/* ── 空状态 ── */
.empty-state {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    flex: 1;
    color: #8e99ab;
    padding: 40px 0;
}

.empty-icon {
    color: #c5cad4;
    margin-bottom: 16px;
}

.empty-title {
    font-size: 18px;
    font-weight: 600;
    color: #1a2332;
    margin: 0 0 8px;
}

.empty-desc {
    font-size: 14px;
    margin: 0 0 20px;
    color: #8e99ab;
}

.suggestion-list {
    display: flex;
    flex-direction: column;
    gap: 10px;
    width: 400px;
    max-width: 90%;
}

.suggestion-item {
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 12px 16px;
    background: #fff;
    border: 1px solid #e8ecf0;
    border-radius: 10px;
    cursor: pointer;
    transition: all 0.2s ease;
    font-size: 14px;
    color: #333;
    box-shadow: 0 1px 3px rgba(0, 0, 0, 0.04);
}

.suggestion-item:hover {
    border-color: #667eea;
    background: #f8f9ff;
    box-shadow: 0 2px 8px rgba(102, 126, 234, 0.12);
    transform: translateY(-1px);
}

.suggestion-icon {
    font-size: 18px;
}

/* ── 消息气泡 ── */
.message-item {
    display: flex;
    gap: 12px;
    max-width: 85%;
    animation: fadeInUp 0.3s ease;
}

@keyframes fadeInUp {
    from {
        opacity: 0;
        transform: translateY(10px);
    }
    to {
        opacity: 1;
        transform: translateY(0);
    }
}

.user-message {
    align-self: flex-end;
    flex-direction: row-reverse;
}

.agent-message {
    align-self: flex-start;
}

.message-avatar {
    flex-shrink: 0;
}

.avatar-img {
    width: 36px;
    height: 36px;
    border-radius: 50%;
    object-fit: cover;
    background: #e8ecf0;
}

.agent-avatar-icon {
    width: 36px;
    height: 36px;
    border-radius: 50%;
    background: linear-gradient(135deg, #667eea, #764ba2);
    display: flex;
    align-items: center;
    justify-content: center;
    color: #fff;
}

.message-bubble {
    padding: 12px 16px;
    border-radius: 12px;
    font-size: 14px;
    line-height: 1.6;
    word-break: break-word;
    position: relative;
    box-shadow: 0 1px 3px rgba(0, 0, 0, 0.06);
}

.user-message .message-bubble {
    background: linear-gradient(135deg, #667eea, #764ba2);
    color: #fff;
    border-bottom-right-radius: 4px;
}

.agent-message .message-bubble {
    background: #fff;
    color: #333;
    border: 1px solid #e8ecf0;
    border-bottom-left-radius: 4px;
}

.message-bubble.has-error {
    background: #fff5f5;
    border-color: #ffcccc;
    color: #cc4444;
}

.message-content {
    white-space: pre-wrap;
}

.message-content :deep(.msg-link) {
    color: inherit;
    text-decoration: underline;
    opacity: 0.8;
}
.user-message .message-content :deep(.msg-link) {
    color: #fff;
}

.message-time {
    font-size: 11px;
    color: inherit;
    opacity: 0.5;
    margin-top: 6px;
    text-align: right;
}

/* ── 加载动画 ── */
.thinking-bubble {
    padding: 16px 24px;
}

.thinking-dots {
    display: flex;
    gap: 5px;
    align-items: center;
}

.dot {
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background: #c5cad4;
    animation: dotBounce 1.4s ease-in-out infinite;
}

.dot:nth-child(1) { animation-delay: 0s; }
.dot:nth-child(2) { animation-delay: 0.2s; }
.dot:nth-child(3) { animation-delay: 0.4s; }

@keyframes dotBounce {
    0%, 60%, 100% {
        transform: translateY(0);
        opacity: 0.4;
    }
    30% {
        transform: translateY(-8px);
        opacity: 1;
    }
}

/* ── 输入区域 ── */
.input-area {
    padding: 16px 24px 20px;
    background: #fff;
    border-top: 1px solid #e8ecf0;
    flex-shrink: 0;
}

.input-wrapper {
    display: flex;
    align-items: flex-end;
    gap: 12px;
    background: #f5f7fa;
    border: 1px solid #e0e4ea;
    border-radius: 12px;
    padding: 8px 8px 8px 16px;
    transition: border-color 0.2s;
}

.input-wrapper:focus-within {
    border-color: #667eea;
    background: #fff;
}

.chat-input {
    flex: 1;
    border: none;
    outline: none;
    background: transparent;
    font-size: 14px;
    line-height: 1.5;
    color: #333;
    resize: none;
    font-family: inherit;
    max-height: 150px;
    min-height: 24px;
}

.chat-input::placeholder {
    color: #aab2bd;
}

.send-btn {
    width: 40px;
    height: 40px;
    border: none;
    border-radius: 10px;
    background: #e0e4ea;
    color: #8e99ab;
    cursor: pointer;
    display: flex;
    align-items: center;
    justify-content: center;
    transition: all 0.2s;
    flex-shrink: 0;
}

.send-btn.has-text {
    background: linear-gradient(135deg, #667eea, #764ba2);
    color: #fff;
}

.send-btn.has-text:hover {
    box-shadow: 0 4px 12px rgba(102, 126, 234, 0.35);
    transform: scale(1.05);
}

.send-btn:disabled {
    cursor: not-allowed;
    opacity: 0.5;
}

.sending-text {
    font-weight: 700;
    font-size: 18px;
}

.input-hint {
    margin: 8px 0 0;
    font-size: 12px;
    color: #aab2bd;
    text-align: center;
}

/* ── 工具调用进度 ── */
.tool-calls-list {
    margin-bottom: 10px;
    display: flex;
    flex-direction: column;
    gap: 6px;
}

.tool-call-item {
    display: flex;
    align-items: center;
    gap: 8px;
    padding: 6px 10px;
    border-radius: 8px;
    font-size: 12px;
    background: #f0f2ff;
    border: 1px solid #dde0f5;
    transition: all 0.3s;
}

.tool-call-item.tool-running {
    background: #f8f9ff;
    border-color: #c5cbf0;
    animation: pulse-border 1.5s ease-in-out infinite;
}

.tool-call-item.tool-done {
    background: #f0faf5;
    border-color: #c5e8d3;
}

@keyframes pulse-border {
    0%, 100% { border-color: #c5cbf0; }
    50% { border-color: #667eea; }
}

.tool-indicator {
    width: 16px;
    height: 16px;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
}

.tool-spinner {
    width: 12px;
    height: 12px;
    border: 2px solid #c5cbf0;
    border-top-color: #667eea;
    border-radius: 50%;
    animation: spin 0.6s linear infinite;
}

@keyframes spin {
    to { transform: rotate(360deg); }
}

.tool-check {
    color: #2ecc71;
    font-size: 12px;
    font-weight: 700;
}

.tool-name {
    font-weight: 600;
    color: #4a5099;
    font-family: 'Consolas', monospace;
    font-size: 11px;
}

.tool-summary {
    color: #666;
    font-size: 11px;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
    max-width: 200px;
}

/* ── Markdown 渲染样式 ── */
.message-content.markdown-body {
    line-height: 1.75;
}

/* 表格 */
.markdown-body :deep(table) {
    width: 100%;
    border-collapse: collapse;
    margin: 12px 0;
    font-size: 13px;
    background: #fafbfc;
    border-radius: 8px;
    overflow: hidden;
    box-shadow: 0 1px 4px rgba(0, 0, 0, 0.06);
}

.markdown-body :deep(thead) {
    background: linear-gradient(135deg, #667eea, #764ba2);
    color: #fff;
}

.markdown-body :deep(th) {
    padding: 10px 14px;
    text-align: center;
    font-weight: 600;
    font-size: 12px;
    white-space: nowrap;
}

.markdown-body :deep(td) {
    padding: 8px 14px;
    border-bottom: 1px solid #eef1f5;
    color: #333;
    text-align: center;
}

.markdown-body :deep(tr:last-child td) {
    border-bottom: none;
}

.markdown-body :deep(tbody tr:nth-child(even)) {
    background: #f5f7fa;
}

.markdown-body :deep(tbody tr:hover) {
    background: #eef0ff;
}

/* 标题 */
.markdown-body :deep(h1) { font-size: 18px; margin: 16px 0 8px; color: #1a2332; }
.markdown-body :deep(h2) { font-size: 16px; margin: 14px 0 6px; color: #1a2332; border-bottom: 1px solid #e8ecf0; padding-bottom: 4px; }
.markdown-body :deep(h3) { font-size: 15px; margin: 12px 0 4px; color: #333; }
.markdown-body :deep(h4) { font-size: 14px; margin: 10px 0 4px; color: #555; }

/* 列表 */
.markdown-body :deep(ul),
.markdown-body :deep(ol) {
    padding-left: 20px;
    margin: 8px 0;
}

.markdown-body :deep(li) {
    margin: 2px 0;
}

/* 代码块 */
.markdown-body :deep(pre) {
    background: #1e1e2e;
    color: #cdd6f4;
    padding: 14px 18px;
    border-radius: 8px;
    overflow-x: auto;
    margin: 10px 0;
    font-size: 13px;
    line-height: 1.5;
}

.markdown-body :deep(code) {
    font-family: 'Consolas', 'Courier New', monospace;
    font-size: 13px;
}

.markdown-body :deep(p code),
.markdown-body :deep(li code) {
    background: #f0f0f5;
    color: #d63384;
    padding: 1px 6px;
    border-radius: 4px;
}

.markdown-body :deep(pre code) {
    background: transparent;
    color: inherit;
    padding: 0;
}

/* 引用 */
.markdown-body :deep(blockquote) {
    border-left: 3px solid #667eea;
    margin: 10px 0;
    padding: 6px 14px;
    background: #f8f9ff;
    color: #5a5f7a;
    border-radius: 0 6px 6px 0;
}

/* 分隔线 */
.markdown-body :deep(hr) {
    border: none;
    border-top: 1px solid #e8ecf0;
    margin: 14px 0;
}

/* 加粗 */
.markdown-body :deep(strong) {
    font-weight: 700;
    color: #1a2332;
}

/* 行内文本 */
.markdown-body :deep(p) {
    margin: 6px 0;
}

/* 链接 */
.markdown-body :deep(a) {
    color: #667eea;
    text-decoration: none;
}
.markdown-body :deep(a:hover) {
    text-decoration: underline;
}
</style>
