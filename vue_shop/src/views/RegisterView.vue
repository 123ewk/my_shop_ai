<template>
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
        <div class="register">
            <div class="logo">
                <img src="../assets/logo.png" alt="">
            </div>
            <div class="register-form">
                <h2>用户注册</h2>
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
                        <span class="input-icon">😊</span>
                        <input 
                            type="text" 
                            v-model="form.nick_name"
                            @input="validateField('nick_name')"
                            @blur="validateField('nick_name')"
                            placeholder="请输入昵称" 
                            class="form-input"
                        >
                    </div>
                    <div v-if="errors.nick_name" class="error-message">{{ errors.nick_name }}</div>
                </div>
                <div class="form-item">
                    <div class="input-wrapper">
                        <span class="input-icon">📱</span>
                        <input 
                            type="text" 
                            v-model="form.phone"
                            @input="validateField('phone')"
                            @blur="validateField('phone')"
                            placeholder="请输入手机号" 
                            class="form-input"
                        >
                    </div>
                    <div v-if="errors.phone" class="error-message">{{ errors.phone }}</div>
                </div>
                <div class="form-item">
                    <div class="input-wrapper">
                        <span class="input-icon">📧</span>
                        <input 
                            type="email" 
                            v-model="form.email"
                            @input="validateField('email')"
                            @blur="validateField('email')"
                            placeholder="请输入邮箱" 
                            class="form-input"
                        >
                    </div>
                    <div v-if="errors.email" class="error-message">{{ errors.email }}</div>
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
                <div class="form-item">
                    <div class="input-wrapper">
                        <span class="input-icon">🔒</span>
                        <input 
                            :type="showConfirmPassword ? 'text' : 'password'" 
                            v-model="form.confirm_password"
                            @input="validateField('confirm_password')"
                            @blur="validateField('confirm_password')"
                            placeholder="请确认密码" 
                            class="form-input"
                        >
                        <button 
                            type="button" 
                            class="password-toggle"
                            @click="showConfirmPassword = !showConfirmPassword"
                            title="切换密码可见性"
                        >
                            {{ showConfirmPassword ? '👁️' : '👁️‍🗨️' }}
                        </button>
                    </div>
                    <div v-if="errors.confirm_password" class="error-message">{{ errors.confirm_password }}</div>
                </div>
                <div class="form-item">
                    <div class="input-wrapper">
                        <span class="input-icon">👥</span>
                        <input 
                            type="text" 
                            v-model="form.team_name"
                            placeholder="请输入团队名称（可选）" 
                            class="form-input"
                            maxlength="64"
                        >
                    </div>
                    <div class="field-hint">输入团队名称可加入该团队</div>
                </div>
                <button class="register-btn" @click="handleRegister" :disabled="loading">
                    {{ loading ? '注册中...' : '立即注册' }}
                </button>
                <button class="reset-btn" @click="handleReset">重置</button>
                
                <div class="form-footer">
                    <button class="login-link-btn" @click="handleGoLogin">已有账号？去登录</button>
                </div>
            </div>
        </div>
        
        <div v-if="showSuccessModal" class="modal-overlay" @click="closeModal">
            <div class="modal-content" @click.stop>
                <div class="modal-header">
                    <h3>提示</h3>
                    <button class="close-btn" @click="closeModal">×</button>
                </div>
                <div class="modal-body">
                    <div class="success-icon pulse-animation">✅</div>
                    <p class="success-message">{{ successMessage }}</p>
                </div>
                <div class="modal-footer">
                    <button class="confirm-btn" @click="closeModal">确定</button>
                </div>
            </div>
        </div>
        
        <div v-if="showErrorModal" class="modal-overlay" @click="closeErrorModal">
            <div class="modal-content" @click.stop>
                <div class="modal-header">
                    <h3>提示</h3>
                    <button class="close-btn" @click="closeErrorModal">×</button>
                </div>
                <div class="modal-body">
                    <div class="error-icon">❌</div>
                    <p class="error-message">{{ errorMessage }}</p>
                </div>
                <div class="modal-footer">
                    <button class="confirm-btn" @click="closeErrorModal">确定</button>
                </div>
            </div>
        </div>
    </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { register } from '../api/index.js'

const router = useRouter()

const form = reactive({
    username: '',
    nick_name: '',
    phone: '',
    email: '',
    password: '',
    confirm_password: '',
    team_name: ''
})

const loading = ref(false)
const showPassword = ref(false)
const showConfirmPassword = ref(false)

const errors = reactive({
    username: '',
    nick_name: '',
    phone: '',
    email: '',
    password: '',
    confirm_password: ''
})

const showSuccessModal = ref(false)
const successMessage = ref('')
const showErrorModal = ref(false)
const errorMessage = ref('')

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
    nick_name: (value) => {
        if (!value) {
            return '请输入昵称'
        }
        if (value.length < 2) {
            return '昵称至少2个字符'
        }
        if (value.length > 20) {
            return '昵称最多20个字符'
        }
        return ''
    },
    phone: (value) => {
        if (!value) {
            return '请输入手机号'
        }
        const phoneReg = /^1[3-9]\d{9}$/
        if (!phoneReg.test(value)) {
            return '请输入正确的手机号'
        }
        return ''
    },
    email: (value) => {
        if (!value) {
            return '请输入邮箱'
        }
        const emailReg = /^[^\s@]+@[^\s@]+\.[^\s@]+$/
        if (!emailReg.test(value)) {
            return '请输入正确的邮箱格式'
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
    },
    confirm_password: (value) => {
        if (!value) {
            return '请确认密码'
        }
        if (value !== form.password) {
            return '两次密码输入不一致'
        }
        return ''
    }
}

const validateField = (field) => {
    errors[field] = validateRules[field](form[field])
}

const validateForm = () => {
    let isValid = true
    Object.keys(form).forEach(field => {
        if (field !== 'team_name') {
            const error = validateRules[field](form[field])
            errors[field] = error
            if (error) {
                isValid = false
            }
        }
    })
    return isValid
}

const handleRegister = async () => {
    const isValid = validateForm()
    
    if (isValid) {
        loading.value = true
        
        try {
            const registerData = {
                username: form.username,
                nick_name: form.nick_name,
                phone: form.phone,
                email: form.email,
                password: form.password,
                confirm_password: form.confirm_password
            }
            if (form.team_name && form.team_name.trim()) {
                registerData.team_name = form.team_name.trim()
            }
            
            const response = await register(registerData)
            console.log('注册成功', response)
            
            successMessage.value = '注册成功，即将跳转到登录页面'
            showSuccessModal.value = true
            
            setTimeout(() => {
                router.push('/login')
            }, 2000)
        } catch (error) {
            console.error('注册失败', error)
            
            if (error.isNetworkError) {
                errorMessage.value = '网络连接失败，请检查后端服务是否启动'
            } else {
                errorMessage.value = '注册失败：' + (error.message || '未知错误')
            }
            
            showErrorModal.value = true
        } finally {
            loading.value = false
        }
    } else {
        errorMessage.value = '请检查表单填写是否正确'
        showErrorModal.value = true
    }
}

const handleReset = () => {
    Object.keys(form).forEach(key => {
        form[key] = ''
    })
    Object.keys(errors).forEach(key => {
        errors[key] = ''
    })
}

const handleGoLogin = () => {
    router.push('/login')
}

const closeModal = () => {
    showSuccessModal.value = false
    successMessage.value = ''
    router.push('/login')
}

const closeErrorModal = () => {
    showErrorModal.value = false
    errorMessage.value = ''
}
</script>

<style scoped>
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
    overflow-y: auto;
    padding: 20px 0;
    position: relative;
    overflow-x: hidden;
}

.bg-decoration {
    position: fixed;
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
    position: fixed;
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

.register {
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

.register:hover {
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

.register-form h2 {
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

.field-hint {
    margin-top: 5px;
    padding-left: 45px;
    font-size: 12px;
    color: #999;
    line-height: 1.4;
}

.error-message {
    margin-top: 5px;
    padding-left: 45px;
    font-size: 12px;
    color: #ff6b6b;
    line-height: 1.4;
}

.register-btn {
    width: 100%;
    padding: 12px;
    background: linear-gradient(135deg, #ff9a9e 0%, #fecfef 50%, #fcb69f 100%);
    color: white;
    border: none;
    border-radius: 10px;
    font-size: 16px;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.3s ease, transform 0.1s ease;
    box-shadow: 0 4px 15px rgba(255, 154, 158, 0.4);
}

.register-btn:hover {
    background: linear-gradient(135deg, #fcb69f 0%, #ff9a9e 50%, #fecfef 100%);
    box-shadow: 0 6px 20px rgba(255, 154, 158, 0.5);
    transform: translateY(-2px);
}

.register-btn:active {
    transform: translateY(1px);
}

.register-btn:disabled {
    opacity: 0.7;
    cursor: not-allowed;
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

.form-footer {
    margin-top: 15px;
    text-align: center;
}

.login-link-btn {
    width: 100%;
    padding: 12px;
    background-color: transparent;
    color: #ff9a9e;
    border: 2px solid #ff9a9e;
    border-radius: 10px;
    font-size: 16px;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.3s ease;
}

.login-link-btn:hover {
    background: linear-gradient(135deg, #ff9a9e 0%, #fcb69f 100%);
    color: white;
    border-color: transparent;
    box-shadow: 0 4px 15px rgba(255, 154, 158, 0.3);
}

@media (max-width: 500px) {
    .register {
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

.pulse-animation {
    animation: pulse 3s infinite ease-in-out;
}
</style>
