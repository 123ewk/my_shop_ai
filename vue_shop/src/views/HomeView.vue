<template>
    <div class="home-content">
        <div class="content-body">
            <div class="welcome-section">
                <h3>欢迎回来！</h3>
                <p v-if="isNoPermission" class="no-permission-tip">
                    您当前为无权限用户，仅可查看首页。如需更多权限，请联系管理员。
                </p>
                <p v-else>这里是电商后台管理系统的首页，您可以通过下方卡片快速访问各功能模块。</p>
            </div>
            
            <template v-if="!isNoPermission">
                <div class="nav-section">
                    <h4 class="section-title">用户管理</h4>
                    <div class="nav-cards">
                        <div class="nav-card" @click="navigateTo('/menu/users/list')">
                            <div class="nav-icon">👥</div>
                            <div class="nav-info">
                                <h5>用户列表</h5>
                                <p>管理系统用户账户</p>
                            </div>
                        </div>
                        <div class="nav-card" @click="navigateTo('/menu/users/my_info')">
                            <div class="nav-icon">�</div>
                            <div class="nav-info">
                                <h5>个人信息</h5>
                                <p>查看和编辑个人资料</p>
                            </div>
                        </div>
                        <div class="nav-card" @click="navigateTo('/menu/access/details')">
                            <div class="nav-icon">🔐</div>
                            <div class="nav-info">
                                <h5>角色管理</h5>
                                <p>管理用户角色权限</p>
                            </div>
                        </div>
                        <div class="nav-card" @click="navigateTo('/menu/team_invite')">
                            <div class="nav-icon">✉️</div>
                            <div class="nav-info">
                                <h5>团队邀请</h5>
                                <p>邀请新成员加入团队</p>
                            </div>
                        </div>
                    </div>
                </div>

                <div class="nav-section">
                    <h4 class="section-title">商品管理</h4>
                    <div class="nav-cards">
                        <div class="nav-card" @click="navigateTo('/menu/goods/classify')">
                            <div class="nav-icon">📂</div>
                            <div class="nav-info">
                                <h5>商品分类</h5>
                                <p>管理商品分类目录</p>
                            </div>
                        </div>
                        <div class="nav-card" @click="navigateTo('/menu/goods/list')">
                            <div class="nav-icon">📦</div>
                            <div class="nav-info">
                                <h5>商品列表</h5>
                                <p>管理所有商品信息</p>
                            </div>
                        </div>
                    </div>
                </div>

                <div class="nav-section">
                    <h4 class="section-title">订单与数据</h4>
                    <div class="nav-cards">
                        <div class="nav-card" @click="navigateTo('/menu/order/list')">
                            <div class="nav-icon">📋</div>
                            <div class="nav-info">
                                <h5>订单列表</h5>
                                <p>查看和处理订单</p>
                            </div>
                        </div>
                        <div class="nav-card" @click="navigateTo('/menu/data_analytics/details')">
                            <div class="nav-icon">📊</div>
                            <div class="nav-info">
                                <h5>数据分析</h5>
                                <p>查看业务数据报表</p>
                            </div>
                        </div>
                    </div>
                </div>
            </template>
            
            <div v-else class="no-permission-content">
                <div class="no-permission-icon">
                    <svg viewBox="0 0 24 24" width="80" height="80" stroke="currentColor" stroke-width="1.5" fill="none">
                        <circle cx="12" cy="12" r="10"></circle>
                        <line x1="12" y1="8" x2="12" y2="12"></line>
                        <line x1="12" y1="16" x2="12.01" y2="16"></line>
                    </svg>
                </div>
                <h4 class="no-permission-title">无权限访问</h4>
                <p class="no-permission-desc">您当前为无权限用户，仅可查看首页内容。</p>
                <p class="no-permission-desc">如需获取更多权限，请联系系统管理员。</p>
            </div>
        </div>
        <div class="content-footer">
            <p v-if="isNoPermission">无权限用户 - 权限等级: {{ userLevel }}</p>
            <p v-else>{{ isAdmin ? '超级管理员' : '只读用户' }} - 权限等级: {{ userLevel }}</p>
        </div>
    </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useStore } from 'vuex'

const router = useRouter()
const route = useRoute()
const store = useStore()

const showWelcomeModal = ref(false)
const welcomeMessage = ref('')

const isAdmin = computed(() => store.getters.isAdmin)
const userLevel = computed(() => store.getters.userLevel)
const isNoPermission = computed(() => userLevel.value !== 0 && userLevel.value !== 1)

onMounted(() => {
    if (route.query.from_login === 'true') {
        showWelcomeAlert()
        router.replace({ query: {} })
    }
})

/**
 * 显示欢迎提示
 */
const showWelcomeAlert = () => {
    const hour = new Date().getHours()
    let greeting = ''
    if (hour < 6) {
        greeting = '夜深了'
    } else if (hour < 9) {
        greeting = '早上好'
    } else if (hour < 12) {
        greeting = '上午好'
    } else if (hour < 14) {
        greeting = '中午好'
    } else if (hour < 18) {
        greeting = '下午好'
    } else {
        greeting = '晚上好'
    }
    welcomeMessage.value = `${greeting}！欢迎登录电商后台管理系统`
    showWelcomeModal.value = true
}

/**
 * 导航到指定路径
 * @param {string} path - 目标路径
 */
const navigateTo = (path) => {
    router.push(path)
}
</script>

<style scoped>
.home-content {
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

.welcome-section {
    background-color: white;
    padding: 20px;
    border-radius: 8px;
    box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
    margin-bottom: 20px;
}

.welcome-section h3 {
    color: #333;
    font-size: 16px;
    margin-bottom: 8px;
}

.welcome-section p {
    color: #666;
    font-size: 14px;
    line-height: 1.4;
}

.nav-section {
    margin-bottom: 24px;
}

.section-title {
    font-size: 15px;
    font-weight: 600;
    color: #333;
    margin-bottom: 16px;
    padding-left: 12px;
    border-left: 3px solid #409eff;
}

.nav-cards {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(240px, 1fr));
    gap: 16px;
}

.nav-card {
    background-color: white;
    border-radius: 12px;
    padding: 20px;
    display: flex;
    align-items: center;
    gap: 16px;
    cursor: pointer;
    transition: all 0.3s ease;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
    border: 1px solid #ebeef5;
}

.nav-card:hover {
    transform: translateY(-4px);
    box-shadow: 0 8px 20px rgba(0, 0, 0, 0.1);
    border-color: #409eff;
}

.nav-card:active {
    transform: translateY(-2px);
}

.nav-icon {
    width: 48px;
    height: 48px;
    border-radius: 12px;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 24px;
    flex-shrink: 0;
}

.nav-info h5 {
    font-size: 15px;
    font-weight: 600;
    color: #303133;
    margin-bottom: 4px;
}

.nav-info p {
    font-size: 13px;
    color: #909399;
}

.content-footer {
    padding: 15px 20px;
    background-color: #fff;
    border-top: 1px solid #e0e0e0;
    text-align: center;
}

.content-footer p {
    font-size: 12px;
    color: #999;
}

.no-permission-tip {
    color: #e6a23c;
    background-color: #fdf6ec;
    padding: 10px 15px;
    border-radius: 6px;
    border-left: 4px solid #e6a23c;
}

.no-permission-content {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    padding: 60px 20px;
    background-color: white;
    border-radius: 12px;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
}

.no-permission-icon {
    color: #909399;
    margin-bottom: 20px;
}

.no-permission-title {
    font-size: 20px;
    font-weight: 600;
    color: #303133;
    margin-bottom: 12px;
}

.no-permission-desc {
    font-size: 14px;
    color: #606266;
    margin-bottom: 8px;
    text-align: center;
}

@media (max-width: 768px) {
    .content-body {
        padding: 15px;
    }
    
    .nav-cards {
        grid-template-columns: 1fr;
    }
    
    .nav-card {
        padding: 16px;
    }
    
    .nav-icon {
        width: 40px;
        height: 40px;
        font-size: 20px;
    }
}
</style>
