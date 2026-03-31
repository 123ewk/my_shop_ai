<template>
    <!-- 要显示的主体内容 -->
     <div class='main'>
        <!-- 背景装饰元素 -->
        <div class="bg-decoration">
            <div class="floating-circle circle-1"></div>
            <div class="floating-circle circle-2"></div>
            <div class="floating-circle circle-3"></div>
            <div class="floating-circle circle-4"></div>
            <div class="floating-circle circle-5"></div>
        </div>
        <!-- 波浪效果 -->
        <div class="wave-container">
            <div class="wave wave1"></div>
            <div class="wave wave2"></div>
            <div class="wave wave3"></div>
        </div>
        <div class="login">
            <div class="logo">
                <img src="../assets/logo.png" alt="">
            </div>
            <div class="login-form">
                <h2>用户登录</h2>
                <div class="form-item">
                    <div class="input-wrapper">
                        <span class="input-icon">👧</span>
                        <input 
                            type="text" 
                            v-model="form.username"
                            @input="validateField('username')"
                            @blur="validateField('username')"
                            placeholder="请输入用户名" 
                            class="form-input"
                        >
                    </div>
                    <div v-if="errors.username" class="error-message">{{ errors.username }}</div>
                </div>
                <div class="form-item">
                    <div class="input-wrapper">
                        <span class="input-icon">🎁</span>
                        <input 
                            :type="showPassword ? 'text' : 'password'" 
                            v-model="form.password"
                            @input="validateField('password')"
                            @blur="validateField('password')"
                            placeholder="请输入密码" 
                            class="form-input"
                        >
                        <button 
                            type="button" 
                            class="password-toggle"
                            @click="showPassword = !showPassword"
                            title="切换密码可见性"
                        >
                            {{ showPassword ? '👁️' : '👁️‍🗨️' }}
                        </button>
                    </div>
                    <div v-if="errors.password" class="error-message">{{ errors.password }}</div>
                </div>
                <button class="login-btn" @click="handleLogin" :disabled="loading">
                    {{ loading ? '登录中...' : '登录' }}
                </button>
                <button class="reset-btn" @click="handleReset">重置</button>
                
                <!-- 预验证结果 -->
                <div v-if="preValidationResult.message" :class="['prevalidation-result', preValidationResult.success ? 'success' : 'error']">
                    {{ preValidationResult.message }}
                </div>
                
                <div class="form-footer">
                    <div class="footer-links">
                        <button class="forgot-btn" @click="showForgotPassword = true">忘记密码</button>
                        <button class="register-btn" @click="handleRegister">立即注册</button>
                    </div>
                </div>
            </div>
        </div>
        
        <!-- 忘记密码弹窗 -->
        <div v-if="showForgotPassword" class="modal-overlay" @click="closeForgotPassword">
            <div class="modal-content forgot-modal" @click.stop>
                <div class="modal-header">
                    <h3>重置密码</h3>
                    <button class="close-btn" @click="closeForgotPassword">×</button>
                </div>
                <div class="modal-body">
                    <div class="forgot-form">
                        <div class="form-item">
                            <div class="input-wrapper">
                                <span class="input-icon">📱</span>
                                <input 
                                    type="text" 
                                    v-model="forgotForm.phone"
                                    placeholder="请输入手机号" 
                                    class="form-input"
                                >
                            </div>
                            <div v-if="forgotErrors.phone" class="error-message">{{ forgotErrors.phone }}</div>
                        </div>
                        <div class="form-item">
                            <div class="input-wrapper code-input">
                                <span class="input-icon">🔢</span>
                                <input 
                                    type="text" 
                                    v-model="forgotForm.code"
                                    placeholder="请输入验证码" 
                                    class="form-input"
                                >
                                <button 
                                    class="send-code-btn" 
                                    @click="handleSendCode"
                                    :disabled="countdown > 0 || sendingCode"
                                >
                                    {{ countdown > 0 ? `${countdown}s后重试` : (sendingCode ? '发送中...' : '发送验证码') }}
                                </button>
                            </div>
                            <div v-if="forgotErrors.code" class="error-message">{{ forgotErrors.code }}</div>
                        </div>
                        <div class="form-item">
                            <div class="input-wrapper">
                                <span class="input-icon">🔐</span>
                                <input 
                                    :type="showForgotPassword1 ? 'text' : 'password'" 
                                    v-model="forgotForm.password"
                                    placeholder="请输入新密码" 
                                    class="form-input"
                                >
                                <button 
                                    type="button" 
                                    class="password-toggle"
                                    @click="showForgotPassword1 = !showForgotPassword1"
                                >
                                    {{ showForgotPassword1 ? '👁️' : '👁️‍🗨️' }}
                                </button>
                            </div>
                            <div v-if="forgotErrors.password" class="error-message">{{ forgotErrors.password }}</div>
                        </div>
                        <div class="form-item">
                            <div class="input-wrapper">
                                <span class="input-icon">🔐</span>
                                <input 
                                    :type="showForgotPassword2 ? 'text' : 'password'" 
                                    v-model="forgotForm.confirm_password"
                                    placeholder="请确认新密码" 
                                    class="form-input"
                                >
                                <button 
                                    type="button" 
                                    class="password-toggle"
                                    @click="showForgotPassword2 = !showForgotPassword2"
                                >
                                    {{ showForgotPassword2 ? '👁️' : '👁️‍🗨️' }}
                                </button>
                            </div>
                            <div v-if="forgotErrors.confirm_password" class="error-message">{{ forgotErrors.confirm_password }}</div>
                        </div>
                    </div>
                </div>
                <div class="modal-footer">
                    <button class="cancel-btn" @click="closeForgotPassword">取消</button>
                    <button class="confirm-btn" @click="handleResetPassword" :disabled="resettingPassword">
                        {{ resettingPassword ? '重置中...' : '确认重置' }}
                    </button>
                </div>
            </div>
        </div>
        
        <!-- 登录成功弹窗 -->
        <div v-if="showSuccessModal" class="modal-overlay" @click="closeModal">
            <div class="modal-content" @click.stop>
                <div class="modal-header">
                    <h3>提示</h3>
                    <button class="close-btn" @click="closeModal">×</button>
                </div>
                <div class="modal-body">
                    <div class="success-icon pulse-animation">✅</div>
                    <p class="success-message">
                        <span v-for="(char, index) in successMessageChars" :key="index" :style="{ animationDelay: `${index * 0.1}s` }" class="char-animation">
                            {{ char }}
                        </span>
                    </p>
                </div>
                <div class="modal-footer">
                    <button class="confirm-btn" @click="closeModal">确定</button>
                </div>
            </div>
        </div>
        
        <!-- 验证失败弹窗 -->
        <div v-if="showErrorModal" class="modal-overlay error-modal-overlay" @click="closeErrorModal">
            <div class="modal-content error-modal-content" @click.stop>
                <div class="modal-header error-modal-header">
                    <h3>提示</h3>
                    <button class="close-btn" @click="closeErrorModal">×</button>
                </div>
                <div class="modal-body">
                    <div class="error-icon shake-animation">❌</div>
                    <p class="error-message-modal">
                        <span v-for="(char, index) in errorMessageChars" :key="index" :style="{ animationDelay: `${index * 0.05}s` }" class="error-char-animation">
                            {{ char }}
                        </span>
                    </p>
                </div>
                <div class="modal-footer">
                    <button class="confirm-btn error-confirm-btn" @click="closeErrorModal">确定</button>
                </div>
            </div>
        </div>
     </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import { useStore } from 'vuex'
import { login, verifyToken, sendSMSCode, resetPassword } from '../api/index.js'

const router = useRouter()
const store = useStore()

onMounted(async () => {
    const token = localStorage.getItem('token')
    
    if (token) {
        try {
            await verifyToken()
            router.push('/')
        } catch (error) {
            localStorage.removeItem('token')
            console.log('token已过期，请重新登录')
        }
    }
})

onUnmounted(() => {
    if (auto_redirect_timer) {
        clearTimeout(auto_redirect_timer)
        auto_redirect_timer = null
    }
})

// 表单数据
const form = reactive({
    username: '',
    password: ''
})

// 加载状态
const loading = ref(false)

// 密码可见性
const showPassword = ref(false)

// 错误信息
const errors = reactive({
    username: '',
    password: ''
})

// 预验证结果
const preValidationResult = ref({
    success: false,
    message: ''
})

// 登录成功弹窗
const showSuccessModal = ref(false)
const successMessage = ref('')
let auto_redirect_timer = null
const user_clicked_confirm = ref(false)

// 分割成功消息为单个字符，用于动画效果
const successMessageChars = computed(() => {
    return successMessage.value.split('')
})

// 分割错误消息为单个字符，用于动画效果
const errorMessageChars = computed(() => {
    return errorMessage.value.split('')
})

// 验证失败弹窗
const showErrorModal = ref(false)
const errorMessage = ref('')

// 忘记密码相关
const showForgotPassword = ref(false)
const showForgotPassword1 = ref(false)
const showForgotPassword2 = ref(false)
const sendingCode = ref(false)
const resettingPassword = ref(false)
const countdown = ref(0)
let countdownTimer = null

const forgotForm = reactive({
    phone: '',
    code: '',
    password: '',
    confirm_password: ''
})

const forgotErrors = reactive({
    phone: '',
    code: '',
    password: '',
    confirm_password: ''
})

// 关闭忘记密码弹窗
const closeForgotPassword = () => {
    showForgotPassword.value = false
    forgotForm.phone = ''
    forgotForm.code = ''
    forgotForm.password = ''
    forgotForm.confirm_password = ''
    forgotErrors.phone = ''
    forgotErrors.code = ''
    forgotErrors.password = ''
    forgotErrors.confirm_password = ''
    if (countdownTimer) {
        clearInterval(countdownTimer)
        countdownTimer = null
    }
    countdown.value = 0
}

// 发送验证码
const handleSendCode = async () => {
    const phone = forgotForm.phone.trim()
    
    if (!phone) {
        forgotErrors.phone = '请输入手机号'
        return
    }
    
    if (!/^1[3-9]\d{9}$/.test(phone)) {
        forgotErrors.phone = '手机号格式错误'
        return
    }
    
    forgotErrors.phone = ''
    sendingCode.value = true
    
    try {
        const response = await sendSMSCode({ phone })
        
        // 开发环境：直接显示验证码
        if (response.code) {
            successMessage.value = `验证码已生成：${response.code}（开发模式，请使用此验证码）`
            // 自动填充验证码
            forgotForm.code = response.code
        } else {
            successMessage.value = response.msg || '验证码发送成功'
        }
        showSuccessModal.value = true
        
        // 开始倒计时
        countdown.value = 60
        countdownTimer = setInterval(() => {
            countdown.value--
            if (countdown.value <= 0) {
                clearInterval(countdownTimer)
                countdownTimer = null
            }
        }, 1000)
    } catch (error) {
        errorMessage.value = error.message || '验证码发送失败'
        showErrorModal.value = true
    } finally {
        sendingCode.value = false
    }
}

// 验证忘记密码表单
const validateForgotForm = () => {
    let isValid = true
    
    if (!forgotForm.phone.trim()) {
        forgotErrors.phone = '请输入手机号'
        isValid = false
    } else if (!/^1[3-9]\d{9}$/.test(forgotForm.phone.trim())) {
        forgotErrors.phone = '手机号格式错误'
        isValid = false
    } else {
        forgotErrors.phone = ''
    }
    
    if (!forgotForm.code.trim()) {
        forgotErrors.code = '请输入验证码'
        isValid = false
    } else {
        forgotErrors.code = ''
    }
    
    if (!forgotForm.password.trim()) {
        forgotErrors.password = '请输入新密码'
        isValid = false
    } else if (forgotForm.password.length < 6) {
        forgotErrors.password = '密码长度至少6个字符'
        isValid = false
    } else {
        forgotErrors.password = ''
    }
    
    if (!forgotForm.confirm_password.trim()) {
        forgotErrors.confirm_password = '请确认新密码'
        isValid = false
    } else if (forgotForm.password !== forgotForm.confirm_password) {
        forgotErrors.confirm_password = '两次密码不一致'
        isValid = false
    } else {
        forgotErrors.confirm_password = ''
    }
    
    return isValid
}

// 重置密码
const handleResetPassword = async () => {
    if (!validateForgotForm()) {
        return
    }
    
    resettingPassword.value = true
    
    try {
        const response = await resetPassword({
            phone: forgotForm.phone.trim(),
            code: forgotForm.code.trim(),
            password: forgotForm.password.trim(),
            confirm_password: forgotForm.confirm_password.trim()
        })
        
        successMessage.value = response.msg || '密码重置成功'
        showSuccessModal.value = true
        closeForgotPassword()
    } catch (error) {
        errorMessage.value = error.message || '密码重置失败'
        showErrorModal.value = true
    } finally {
        resettingPassword.value = false
    }
}

// 关闭成功弹窗
const closeModal = () => {
    user_clicked_confirm.value = true
    showSuccessModal.value = false
    successMessage.value = ''
    
    if (auto_redirect_timer) {
        clearTimeout(auto_redirect_timer)
        auto_redirect_timer = null
    }
    
    router.push('/?from_login=true')
}

// 关闭错误弹窗
const closeErrorModal = () => {
    showErrorModal.value = false
    errorMessage.value = ''
}

// 验证规则
const validateRules = {
    username: (value) => {
        if (!value) {
            return '请输入用户名'
        }
        if (value.length < 3) {
            return '用户名至少3个字符'
        }
        if (value.length > 20) {
            return '用户名最多20个字符'
        }
        if (!/^[a-zA-Z0-9_\u4e00-\u9fa5]+$/.test(value)) {
            return '用户名只能包含字母、数字、下划线和中文'
        }
        if (value.includes("'") || value.includes('"')) {
            return '用户名不能包含单引号或双引号'
        }
        return ''
    },
    password: (value) => {
        if (!value) {
            return '请输入密码'
        }
        if (value.length < 6) {
            return '密码至少6个字符'
        }
        return ''
    }
}

// 验证单个字段
const validateField = (field) => {
    errors[field] = validateRules[field](form[field])
}

// 验证所有字段
const validateForm = () => {
    let isValid = true
    Object.keys(form).forEach(field => {
        const error = validateRules[field](form[field])
        errors[field] = error
        if (error) {
            isValid = false
        }
    })
    return isValid
}

// 登录提交
const handleLogin = async () => {
    // 验证所有字段
    const isValid = validateForm()
    
    if (isValid) {
        // 预验证成功
        preValidationResult.value = {
            success: true,
            message: '正在尝试登录...'
        }
        
        // 开始加载
        loading.value = true
        
        try {
            const response = await login(form)
            console.log('登录成功', response)
            
            if (response.token) {
                sessionStorage.clear()
                localStorage.setItem('token', response.token)
                localStorage.setItem('level', response.level)
                localStorage.setItem('user', JSON.stringify(response.user))
                store.dispatch('login', {
                    user: response.user,
                    level: response.level,
                    token: response.token
                })
            }
            
            successMessage.value = '登录成功'
            showSuccessModal.value = true
            user_clicked_confirm.value = false
            
            auto_redirect_timer = setTimeout(() => {
                if (!user_clicked_confirm.value) {
                    router.push('/?from_login=true')
                }
            }, 1000)
        } catch (error) {
            // 登录失败处理
            console.error('登录失败', error)
            
            // 更新预验证结果为登录失败
            preValidationResult.value = {
                success: false,
                message: '登录失败，请重新登录'
            }
            
            // 根据错误类型显示不同的提示
            if (error.isNetworkError) {
                errorMessage.value = '网络连接失败，请检查后端服务是否启动，或稍后重试'
            } else {
                errorMessage.value = '登录失败：' + (error.message || '未知错误')
            }
            
            showErrorModal.value = true
        } finally {
            // 结束加载
            loading.value = false
        }
    } else {
        // 预验证失败
        errorMessage.value = '验证失败，请检查输入'
        showErrorModal.value = true
        console.log('登录失败：表单验证失败', errors)
    }
}

// 注册跳转
const handleRegister = () => {
    router.push('/register')
}

// 重置表单
const handleReset = () => {
    form.username = ''
    form.password = ''
    errors.username = ''
    errors.password = ''
    preValidationResult.value = {
        success: false,
        message: ''
    }
}

// 预验证表单
const handlePreValidate = () => {
    // 验证所有字段
    const isValid = validateForm()
    
    if (isValid) {
        // 预验证成功
        preValidationResult.value = {
            success: true,
            message: '表单验证通过，可以提交登录'
        }
        console.log('预验证成功', form)
    } else {
        // 预验证失败
        errorMessage.value = '表单验证失败，请检查输入'
        showErrorModal.value = true
        console.log('预验证失败', errors)
    }
}
</script>

<style scoped>
/* 全局重置 */
* {
    margin: 0;
    padding: 0;
    box-sizing: border-box;
}

.main {
    width: 100%;
    height: 100vh;
    background: linear-gradient(135deg, #ffecd2 0%, #fcb69f 50%, #ff9a9e 100%);
    display: flex;
    align-items: center;
    justify-content: center;
    font-family: 'Microsoft YaHei', sans-serif;
    position: relative;
    overflow: hidden;
}

.bg-decoration {
    position: absolute;
    width: 100%;
    height: 100%;
    pointer-events: none;
    z-index: 1;
}

.floating-circle {
    position: absolute;
    border-radius: 50%;
    opacity: 0.6;
}

.circle-1 {
    width: 300px;
    height: 300px;
    background: linear-gradient(135deg, rgba(255, 182, 193, 0.6) 0%, rgba(255, 218, 185, 0.4) 100%);
    top: -100px;
    left: -100px;
    animation: float1 8s ease-in-out infinite;
}

.circle-2 {
    width: 200px;
    height: 200px;
    background: linear-gradient(135deg, rgba(255, 228, 225, 0.5) 0%, rgba(255, 192, 203, 0.3) 100%);
    top: 20%;
    right: -50px;
    animation: float2 10s ease-in-out infinite;
}

.circle-3 {
    width: 150px;
    height: 150px;
    background: linear-gradient(135deg, rgba(255, 239, 213, 0.5) 0%, rgba(255, 218, 185, 0.3) 100%);
    bottom: 10%;
    left: 10%;
    animation: float3 12s ease-in-out infinite;
}

.circle-4 {
    width: 250px;
    height: 250px;
    background: linear-gradient(135deg, rgba(255, 182, 193, 0.4) 0%, rgba(255, 160, 122, 0.2) 100%);
    bottom: -80px;
    right: 20%;
    animation: float4 9s ease-in-out infinite;
}

.circle-5 {
    width: 180px;
    height: 180px;
    background: linear-gradient(135deg, rgba(255, 228, 196, 0.5) 0%, rgba(255, 192, 203, 0.3) 100%);
    top: 50%;
    left: 5%;
    animation: float5 11s ease-in-out infinite;
}

.wave-container {
    position: absolute;
    width: 100%;
    height: 100%;
    bottom: 0;
    left: 0;
    z-index: 0;
    overflow: hidden;
}

.wave {
    position: absolute;
    width: 200%;
    height: 200%;
    border-radius: 45%;
    animation: wave-rotate 20s linear infinite;
}

.wave1 {
    background: linear-gradient(135deg, rgba(255, 182, 193, 0.3) 0%, rgba(255, 218, 185, 0.2) 100%);
    bottom: -100%;
    left: -50%;
}

.wave2 {
    background: linear-gradient(135deg, rgba(255, 228, 225, 0.25) 0%, rgba(255, 192, 203, 0.15) 100%);
    bottom: -90%;
    left: -55%;
    animation-duration: 25s;
    animation-direction: reverse;
}

.wave3 {
    background: linear-gradient(135deg, rgba(255, 239, 213, 0.2) 0%, rgba(255, 160, 122, 0.1) 100%);
    bottom: -80%;
    left: -45%;
    animation-duration: 30s;
}

@keyframes float1 {
    0%, 100% { transform: translate(0, 0) rotate(0deg); }
    25% { transform: translate(30px, 30px) rotate(5deg); }
    50% { transform: translate(0, 50px) rotate(0deg); }
    75% { transform: translate(-30px, 30px) rotate(-5deg); }
}

@keyframes float2 {
    0%, 100% { transform: translate(0, 0) scale(1); }
    33% { transform: translate(-40px, 20px) scale(1.1); }
    66% { transform: translate(20px, -30px) scale(0.95); }
}

@keyframes float3 {
    0%, 100% { transform: translate(0, 0) rotate(0deg); }
    50% { transform: translate(50px, -40px) rotate(10deg); }
}

@keyframes float4 {
    0%, 100% { transform: translate(0, 0) scale(1); }
    25% { transform: translate(30px, -20px) scale(1.05); }
    50% { transform: translate(60px, 0) scale(1); }
    75% { transform: translate(30px, 20px) scale(0.95); }
}

@keyframes float5 {
    0%, 100% { transform: translate(0, 0); }
    33% { transform: translate(20px, 30px); }
    66% { transform: translate(-20px, 20px); }
}

@keyframes wave-rotate {
    from { transform: rotate(0deg); }
    to { transform: rotate(360deg); }
}

.login {
    width: 450px;
    padding: 40px;
    background-color: rgba(255, 255, 255, 0.95);
    border-radius: 20px;
    box-shadow: 0 20px 60px rgba(255, 182, 193, 0.3), 0 10px 30px rgba(0, 0, 0, 0.1);
    transition: transform 0.3s ease, box-shadow 0.3s ease;
    position: relative;
    z-index: 10;
    backdrop-filter: blur(10px);
}

.login:hover {
    transform: translateY(-5px);
    box-shadow: 0 15px 35px rgba(0, 0, 0, 0.15);
}

.logo {
    width: 120px;
    height: 120px;
    margin: 0 auto;
    margin-top: -100px;
    margin-bottom: 30px;
    border-radius: 50%;
    background-color: white;
    padding: 10px;
    box-shadow: 0 5px 15px rgba(0, 0, 0, 0.1);
    display: flex;
    align-items: center;
    justify-content: center;
    overflow: hidden;
}

.logo img {
    width: 100%;
    height: 100%;
    object-fit: contain;
}

.login-form h2 {
    text-align: center;
    margin-bottom: 30px;
    color: #333;
    font-size: 24px;
    font-weight: 600;
}

.form-item {
    margin-bottom: 20px;
}

.input-wrapper {
    position: relative;
    width: 100%;
}

.input-icon {
    position: absolute;
    left: 15px;
    top: 50%;
    transform: translateY(-50%);
    color: #ff9a9e;
    font-size: 16px;
    pointer-events: none;
}

.password-toggle {
    position: absolute;
    right: 15px;
    top: 50%;
    transform: translateY(-50%);
    background: none;
    border: none;
    font-size: 16px;
    cursor: pointer;
    padding: 0;
    width: 20px;
    height: 20px;
    display: flex;
    align-items: center;
    justify-content: center;
    color: #ff9a9e;
    transition: color 0.3s ease, transform 0.3s ease;
}

.password-toggle:hover {
    color: #fcb69f;
    transform: translateY(-50%) scale(1.2);
}

.form-input {
    width: 100%;
    padding: 12px 45px 12px 45px;
    border: 1px solid #ddd;
    border-radius: 8px;
    font-size: 16px;
    transition: border-color 0.3s ease;
}

.form-input:focus {
    outline: none;
    border-color: #ff9a9e;
    box-shadow: 0 0 0 3px rgba(255, 154, 158, 0.15);
}

.error-message {
    margin-top: 5px;
    padding-left: 45px;
    font-size: 12px;
    color: #ff6b6b;
    line-height: 1.4;
}

.login-btn {
    width: 100%;
    padding: 14px;
    background: linear-gradient(135deg, #ff9a9e 0%, #fecfef 50%, #fcb69f 100%);
    color: white;
    border: none;
    border-radius: 10px;
    font-size: 16px;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    box-shadow: 0 4px 15px rgba(255, 154, 158, 0.4);
    position: relative;
    overflow: hidden;
}

.login-btn::before {
    content: '';
    position: absolute;
    top: 0;
    left: -100%;
    width: 100%;
    height: 100%;
    background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.3), transparent);
    transition: left 0.5s ease;
}

.login-btn:hover {
    background: linear-gradient(135deg, #fcb69f 0%, #ff9a9e 50%, #fecfef 100%);
    box-shadow: 0 6px 20px rgba(255, 154, 158, 0.5);
    transform: translateY(-2px);
}

.login-btn:hover::before {
    left: 100%;
}

.login-btn:active {
    transform: translateY(0);
    box-shadow: 0 4px 15px rgba(255, 154, 158, 0.4);
}

.reset-btn {
    width: 100%;
    padding: 12px;
    background-color: transparent;
    color: #f5a962;
    border: 2px solid #f5a962;
    border-radius: 10px;
    font-size: 16px;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.3s ease;
    margin-top: 10px;
}

.reset-btn:hover {
    background: linear-gradient(135deg, #f5a962 0%, #fcb69f 100%);
    color: white;
    border-color: transparent;
    box-shadow: 0 4px 15px rgba(245, 169, 98, 0.3);
}

.reset-btn:active {
    transform: translateY(1px);
}

/* 预验证结果 */
.prevalidation-result {
    margin-top: 15px;
    padding: 12px;
    border-radius: 8px;
    font-size: 14px;
    text-align: center;
    transition: all 0.3s ease;
}

.prevalidation-result.success {
    background-color: rgba(76, 175, 80, 0.1);
    color: #4caf50;
    border: 1px solid rgba(76, 175, 80, 0.3);
}

.prevalidation-result.error {
    background-color: rgba(244, 67, 54, 0.1);
    color: #f44336;
    border: 1px solid rgba(244, 67, 54, 0.3);
}

.form-footer {
    margin-top: 15px;
    text-align: center;
}

.footer-links {
    display: flex;
    gap: 10px;
}

.forgot-btn {
    flex: 1;
    padding: 12px;
    background-color: transparent;
    color: #f5a962;
    border: 2px solid #f5a962;
    border-radius: 10px;
    font-size: 14px;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.3s ease;
}

.forgot-btn:hover {
    background: linear-gradient(135deg, #f5a962 0%, #fcb69f 100%);
    color: white;
    border-color: transparent;
    box-shadow: 0 4px 15px rgba(245, 169, 98, 0.3);
}

.register-btn {
    flex: 1;
    padding: 14px;
    background: linear-gradient(135deg, #fbc2eb 0%, #a6c1ee 100%);
    color: white;
    border: none;
    border-radius: 12px;
    font-size: 16px;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    box-shadow: 0 4px 15px rgba(166, 193, 238, 0.4);
    position: relative;
    overflow: hidden;
}

.register-btn::before {
    content: '';
    position: absolute;
    top: 0;
    left: -100%;
    width: 100%;
    height: 100%;
    background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.3), transparent);
    transition: left 0.5s ease;
}

.register-btn:hover {
    background: linear-gradient(135deg, #a6c1ee 0%, #fbc2eb 100%);
    box-shadow: 0 6px 20px rgba(166, 193, 238, 0.5);
    transform: translateY(-2px);
}

.register-btn:hover::before {
    left: 100%;
}

.register-btn:active {
    transform: translateY(0);
    box-shadow: 0 4px 15px rgba(166, 193, 238, 0.4);
}

/* 忘记密码弹窗样式 */
.forgot-modal {
    width: 450px;
    max-width: 90%;
}

.forgot-form {
    text-align: left;
}

.code-input {
    position: relative;
}

.code-input .form-input {
    padding-right: 120px;
}

.send-code-btn {
    position: absolute;
    right: 10px;
    top: 50%;
    transform: translateY(-50%);
    padding: 6px 12px;
    background: linear-gradient(135deg, #ff9a9e 0%, #fcb69f 100%);
    color: white;
    border: none;
    border-radius: 6px;
    font-size: 12px;
    cursor: pointer;
    white-space: nowrap;
    transition: all 0.3s ease;
}

.send-code-btn:hover:not(:disabled) {
    background: linear-gradient(135deg, #fcb69f 0%, #ff9a9e 100%);
}

.send-code-btn:disabled {
    background: #ccc;
    cursor: not-allowed;
}

.cancel-btn {
    padding: 12px 32px;
    background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%);
    color: #495057;
    border: 1px solid #dee2e6;
    border-radius: 10px;
    font-size: 15px;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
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
    border-color: #adb5bd;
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

/* 响应式设计 */
@media (max-width: 500px) {
    .login {
        width: 90%;
        padding: 30px 20px;
    }
    
    .logo {
        width: 100px;
        height: 100px;
        margin-top: -80px;
    }
    
    .modal-content {
        width: 90%;
        margin: 50% auto;
    }
}

/* 弹窗样式 */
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
    z-index: 1000;
    animation: fadeIn 0.3s ease;
}

.modal-content {
    background-color: white;
    border-radius: 12px;
    box-shadow: 0 10px 30px rgba(0, 0, 0, 0.2);
    width: 400px;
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
    padding: 30px;
    text-align: center;
}

.success-icon {
    font-size: 48px;
    margin-bottom: 20px;
    animation: bounce 0.5s ease;
}

.success-message {
    font-size: 16px;
    color: #333;
    margin: 0;
    line-height: 1.5;
    text-align: center;
    padding-left: 0;
}

.error-icon {
    font-size: 48px;
    margin-bottom: 20px;
    animation: bounce 0.5s ease;
}

.error-message {
    font-size: 16px;
    color: #ff6b6b;
    margin: 0;
    line-height: 1.5;
    text-align: center;
    padding-left: 0;
}

.modal-footer {
    padding: 20px;
    border-top: 1px solid #eee;
    display: flex;
    justify-content: center;
}

.confirm-btn {
    padding: 10px 30px;
    background: linear-gradient(135deg, #ff9a9e 0%, #fcb69f 100%);
    color: white;
    border: none;
    border-radius: 10px;
    font-size: 14px;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.3s ease, transform 0.1s ease;
    box-shadow: 0 4px 15px rgba(255, 154, 158, 0.3);
}

.confirm-btn:hover {
    background: linear-gradient(135deg, #fcb69f 0%, #ff9a9e 100%);
    box-shadow: 0 6px 20px rgba(255, 154, 158, 0.4);
}

.confirm-btn:active {
    transform: translateY(1px);
}

/* 动画效果 */
@keyframes fadeIn {
    from {
        opacity: 0;
    }
    to {
        opacity: 1;
    }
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

@keyframes bounce {
    0%, 20%, 50%, 80%, 100% {
        transform: translateY(0);
    }
    40% {
        transform: translateY(-20px);
    }
    60% {
        transform: translateY(-10px);
    }
}

/* 脉冲跳动动画 */
@keyframes pulse {
    0% {
        transform: scale(1) translateY(0);
        opacity: 1;
    }
    25% {
        transform: scale(1.1) translateY(-10px);
        opacity: 0.9;
    }
    50% {
        transform: scale(1) translateY(0);
        opacity: 1;
    }
    75% {
        transform: scale(1.1) translateY(-10px);
        opacity: 0.9;
    }
    100% {
        transform: scale(1) translateY(0);
        opacity: 1;
    }
}

/* 字符逐个跳动动画 */
@keyframes charBounce {
    0% {
        transform: translateY(0);
        opacity: 1;
    }
    25% {
        transform: translateY(-5px);
        opacity: 1;
    }
    50% {
        transform: translateY(0);
        opacity: 1;
    }
    75% {
        transform: translateY(-3px);
        opacity: 1;
    }
    100% {
        transform: translateY(0);
        opacity: 1;
    }
}

/* 应用动画 */
.pulse-animation {
    animation: pulse 3s infinite ease-in-out;
}

.char-animation {
    display: inline-block;
    animation: charBounce 1.5s ease-in-out infinite;
    opacity: 1;
}

/* 错误弹窗特殊样式 */
.error-modal-overlay {
    background-color: rgba(255, 107, 107, 0.2);
}

.error-modal-content {
    border: 2px solid rgba(255, 107, 107, 0.3);
    animation: slideInShake 0.5s ease;
}

.error-modal-header {
    background: linear-gradient(135deg, rgba(255, 107, 107, 0.1) 0%, rgba(255, 154, 158, 0.1) 100%);
}

.error-modal-header h3 {
    color: #ff6b6b;
}

/* 错误图标抖动动画 */
.shake-animation {
    animation: shake 0.6s ease-in-out;
}

/* 错误消息文字样式 */
.error-message-modal {
    font-size: 16px;
    color: #ff6b6b;
    margin: 0;
    line-height: 1.5;
    text-align: center;
    padding-left: 0;
}

/* 错误字符逐个出现动画 */
.error-char-animation {
    display: inline-block;
    animation: errorCharAppear 0.3s ease forwards;
    opacity: 0;
    color: #ff6b6b;
}

/* 错误确认按钮样式 */
.error-confirm-btn {
    background: linear-gradient(135deg, #ff6b6b 0%, #ff9a9e 100%);
}

.error-confirm-btn:hover {
    background: linear-gradient(135deg, #ff9a9e 0%, #ff6b6b 100%);
    box-shadow: 0 6px 20px rgba(255, 107, 107, 0.4);
}

/* 抖动动画 */
@keyframes shake {
    0%, 100% {
        transform: translateX(0);
    }
    10%, 30%, 50%, 70%, 90% {
        transform: translateX(-5px);
    }
    20%, 40%, 60%, 80% {
        transform: translateX(5px);
    }
}

/* 弹窗滑入并抖动 */
@keyframes slideInShake {
    0% {
        transform: translateY(-50px);
        opacity: 0;
    }
    50% {
        transform: translateY(0);
        opacity: 1;
    }
    60%, 80% {
        transform: translateX(-5px);
    }
    70%, 90% {
        transform: translateX(5px);
    }
    100% {
        transform: translateX(0);
        opacity: 1;
    }
}

/* 错误字符出现动画 */
@keyframes errorCharAppear {
    0% {
        opacity: 0;
        transform: translateY(10px) scale(0.8);
    }
    50% {
        transform: translateY(-3px) scale(1.1);
    }
    100% {
        opacity: 1;
        transform: translateY(0) scale(1);
    }
}
</style>