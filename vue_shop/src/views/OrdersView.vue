<template>
    <div class="order-list-content">
        <div class="content-body">
            <div class="page-header">
                <h3>订单管理</h3>
                <div class="header-actions">
                    <div class="filter-group">
                        <select v-model="filterStatus" class="filter-select" @change="handleFilterChange">
                            <option value="">全部状态</option>
                            <option value="0">待支付</option>
                            <option value="1">待发货</option>
                            <option value="2">待收货</option>
                            <option value="3">待评价</option>
                            <option value="4">已完成</option>
                            <option value="5">退单中</option>
                            <option value="6">退单成功</option>
                            <option value="7">货已退回</option>
                        </select>
                    </div>
                    <div class="search-box">
                        <input 
                            type="text" 
                            v-model="searchOrderNo" 
                            placeholder="搜索订单号" 
                            class="search-input"
                            @keyup.enter="handleSearch"
                        >
                        <button v-if="searchOrderNo" class="clear-btn" @click="clearSearch">✕</button>
                        <button class="search-btn" @click="handleSearch">搜索</button>
                    </div>
                </div>
            </div>

            <div class="table-container">
                <table class="order-table">
                    <thead>
                        <tr>
                            <th>订单号</th>
                            <th>商品数量</th>
                            <th>订单金额</th>
                            <th>订单状态</th>
                            <th>发票类型</th>
                            <th>收货地址</th>
                            <th>操作</th>
                        </tr>
                    </thead>
                    <tbody v-if="orderList.length > 0">
                        <tr v-for="order in orderList" :key="order.id">
                            <td class="order-no">{{ order.order_no }}</td>
                            <td>{{ order.number }} 件</td>
                            <td class="price">¥{{ order.total_price.toFixed(2) }}</td>
                            <td>
                                <span class="status-tag" :class="getStatusClass(order.status)">
                                    {{ getStatusText(order.status) }}
                                </span>
                            </td>
                            <td>{{ getFapiaoTypeText(order.fapiao_type) }}</td>
                            <td class="address-cell" :title="order.address">
                                {{ truncateAddress(order.address) }}
                            </td>
                            <td>
                                <button class="action-btn detail-btn" @click="handleViewDetail(order)">
                                    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                                        <path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"/>
                                        <circle cx="12" cy="12" r="3"/>
                                    </svg>
                                    详情
                                </button>
                                <button 
                                    class="action-btn express-btn" 
                                    @click="handleViewExpress(order)"
                                    v-if="order.status !== '0'"
                                >
                                    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                                        <rect x="1" y="3" width="15" height="13"/>
                                        <polygon points="16 8 20 8 23 11 23 16 16 16 16 8"/>
                                        <circle cx="5.5" cy="18.5" r="2.5"/>
                                        <circle cx="18.5" cy="18.5" r="2.5"/>
                                    </svg>
                                    物流
                                </button>
                            </td>
                        </tr>
                    </tbody>
                    <tbody v-else>
                        <tr>
                            <td colspan="7" class="empty-data">
                                <div v-if="loading" class="loading-text">加载中...</div>
                                <div v-else class="no-data">暂无订单数据</div>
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

        <div v-if="showDetailModal" class="modal-overlay" @click.self="closeDetailModal">
            <div class="modal-content detail-modal">
                <div class="modal-header">
                    <h3>订单详情</h3>
                    <button class="modal-close" @click="closeDetailModal">&times;</button>
                </div>
                <div class="modal-body">
                    <div class="detail-section">
                        <h4 class="section-title">基本信息</h4>
                        <div class="detail-grid">
                            <div class="detail-item">
                                <span class="label">订单号：</span>
                                <span class="value order-no-text">{{ currentOrder.order_no }}</span>
                            </div>
                            <div class="detail-item">
                                <span class="label">订单状态：</span>
                                <span class="status-tag" :class="getStatusClass(currentOrder.status)">
                                    {{ getStatusText(currentOrder.status) }}
                                </span>
                            </div>
                            <div class="detail-item">
                                <span class="label">商品数量：</span>
                                <span class="value">{{ currentOrder.number }} 件</span>
                            </div>
                            <div class="detail-item">
                                <span class="label">订单金额：</span>
                                <span class="value price">¥{{ currentOrder.total_price?.toFixed(2) }}</span>
                            </div>
                        </div>
                    </div>

                    <div class="detail-section">
                        <h4 class="section-title">时间信息</h4>
                        <div class="detail-grid">
                            <div class="detail-item">
                                <span class="label">创建时间：</span>
                                <span class="value">{{ currentOrder.create_time || '-' }}</span>
                            </div>
                            <div class="detail-item">
                                <span class="label">支付时间：</span>
                                <span class="value" :class="{ 'highlight-time': currentOrder.pay_time }">
                                    {{ currentOrder.pay_time || '未支付' }}
                                </span>
                            </div>
                            <div class="detail-item">
                                <span class="label">发货时间：</span>
                                <span class="value" :class="{ 'highlight-time': currentOrder.send_time }">
                                    {{ currentOrder.send_time || '未发货' }}
                                </span>
                            </div>
                            <div class="detail-item">
                                <span class="label">收货时间：</span>
                                <span class="value" :class="{ 'highlight-time': currentOrder.receive_time }">
                                    {{ currentOrder.receive_time || '未收货' }}
                                </span>
                            </div>
                            <div class="detail-item" v-if="currentOrder.comment_time">
                                <span class="label">评价时间：</span>
                                <span class="value highlight-time">{{ currentOrder.comment_time }}</span>
                            </div>
                            <div class="detail-item" v-if="currentOrder.cancel_time">
                                <span class="label">取消时间：</span>
                                <span class="value cancel-time">{{ currentOrder.cancel_time }}</span>
                            </div>
                        </div>
                    </div>

                    <div class="detail-section">
                        <h4 class="section-title">发票信息</h4>
                        <div class="detail-grid">
                            <div class="detail-item">
                                <span class="label">发票类型：</span>
                                <span class="value">{{ getFapiaoTypeText(currentOrder.fapiao_type) }}</span>
                            </div>
                            <div class="detail-item full-width" v-if="currentOrder.fapiao_type !== '2'">
                                <span class="label">发票内容：</span>
                                <span class="value">{{ currentOrder.fapiao_content || '-' }}</span>
                            </div>
                        </div>
                    </div>

                    <div class="detail-section">
                        <h4 class="section-title">收货信息</h4>
                        <div class="detail-grid">
                            <div class="detail-item full-width">
                                <span class="label">收货地址：</span>
                                <span class="value">{{ currentOrder.address }}</span>
                            </div>
                        </div>
                    </div>

                    <div class="detail-section" v-if="orderDetails.length > 0">
                        <h4 class="section-title">商品明细</h4>
                        <div class="goods-list">
                            <div class="goods-item" v-for="detail in orderDetails" :key="detail.id">
                                <div class="goods-image" v-if="detail.goods_image">
                                    <img :src="`http://127.0.0.1:5000${detail.goods_image}`" alt="商品图片" />
                                </div>
                                <div class="goods-image goods-image-placeholder" v-else>
                                    <span>暂无图片</span>
                                </div>
                                <div class="goods-info">
                                    <span class="goods-name">{{ detail.goods_name || `商品ID: ${detail.goods_id}` }}</span>
                                    <span class="goods-number">× {{ detail.number }}</span>
                                </div>
                                <div class="goods-price">
                                    <span class="unit-price">单价: ¥{{ detail.price?.toFixed(2) }}</span>
                                    <span class="total-price">小计: ¥{{ detail.total_price?.toFixed(2) }}</span>
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
                <div class="modal-footer">
                    <button class="btn-cancel" @click="closeDetailModal">关闭</button>
                </div>
            </div>
        </div>

        <div v-if="showExpressModal" class="modal-overlay" @click.self="closeExpressModal">
            <div class="modal-content express-modal">
                <div class="modal-header">
                    <h3>物流信息</h3>
                    <button class="modal-close" @click="closeExpressModal">&times;</button>
                </div>
                <div class="modal-body">
                    <div v-if="expressInfo" class="express-content">
                        <div class="express-header">
                            <div class="express-company">
                                <span class="label">快递公司：</span>
                                <span class="value">{{ expressInfo.express_name }}</span>
                            </div>
                            <div class="express-no">
                                <span class="label">快递单号：</span>
                                <span class="value highlight">{{ expressInfo.express_no }}</span>
                            </div>
                        </div>
                        <div class="express-timeline" v-if="expressInfo.content && expressInfo.content.length > 0">
                            <h4 class="timeline-title">物流轨迹</h4>
                            <div class="timeline-list">
                                <div 
                                    class="timeline-item" 
                                    v-for="(item, index) in expressInfo.content" 
                                    :key="index"
                                    :class="{ 'is-latest': index === 0 }"
                                >
                                    <div class="timeline-dot"></div>
                                    <div class="timeline-info">
                                        <div class="timeline-time">{{ getExpressTime(item) }}</div>
                                        <div class="timeline-context">{{ getExpressContext(item) }}</div>
                                    </div>
                                </div>
                            </div>
                        </div>
                        <div class="express-empty" v-else>
                            <p>暂无物流轨迹信息</p>
                        </div>
                        <div class="express-time">
                            <span class="label">更新时间：</span>
                            <span class="value">{{ expressInfo.update_time }}</span>
                        </div>
                    </div>
                    <div v-else class="express-empty">
                        <p>暂无物流信息</p>
                    </div>
                </div>
                <div class="modal-footer">
                    <button class="btn-cancel" @click="closeExpressModal">关闭</button>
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
import { getOrderList, getOrderDetail, getOrderExpress } from '../api/index'

const orderList = ref([])
const loading = ref(false)
const searchOrderNo = ref('')
const filterStatus = ref('')
const currentPage = ref(1)
const pageSize = ref(10)
const total = ref(0)

const showDetailModal = ref(false)
const currentOrder = ref({})
const orderDetails = ref([])

const showExpressModal = ref(false)
const expressInfo = ref(null)

const showToast = ref(false)
const toastType = ref('success')
const toastTitle = ref('')
const toastMessage = ref('')
const toastDuration = ref(3000)
const toastKey = ref(0)
let toastTimer = null

const totalPages = computed(() => Math.ceil(total.value / pageSize.value) || 1)

/**
 * 获取订单状态文本
 * @param {string} status - 订单状态码
 * @returns {string} 状态文本
 */
const getStatusText = (status) => {
    const statusMap = {
        '0': '待支付',
        '1': '待发货',
        '2': '待收货',
        '3': '待评价',
        '4': '已完成',
        '5': '退单中',
        '6': '退单成功',
        '7': '货已退回'
    }
    return statusMap[status] || '未知状态'
}

/**
 * 获取订单状态样式类名
 * @param {string} status - 订单状态码
 * @returns {string} 样式类名
 */
const getStatusClass = (status) => {
    const classMap = {
        '0': 'status-pending',
        '1': 'status-waiting',
        '2': 'status-shipping',
        '3': 'status-review',
        '4': 'status-completed',
        '5': 'status-refunding',
        '6': 'status-refunded',
        '7': 'status-returned'
    }
    return classMap[status] || ''
}

/**
 * 获取发票类型文本
 * @param {string} type - 发票类型码
 * @returns {string} 发票类型文本
 */
const getFapiaoTypeText = (type) => {
    const typeMap = {
        '0': '普通发票',
        '1': '电子发票',
        '2': '不开发票'
    }
    return typeMap[type] || '未知类型'
}

/**
 * 截断地址显示
 * @param {string} address - 完整地址
 * @returns {string} 截断后的地址
 */
const truncateAddress = (address) => {
    if (!address) return '-'
    return address.length > 20 ? address.substring(0, 20) + '...' : address
}

/**
 * 获取物流时间
 * @param {Object|string} item - 物流项
 * @returns {string} 时间字符串
 */
const getExpressTime = (item) => {
    if (typeof item === 'string') return ''
    const timeKeys = ['time', 'datetime', 'timestamp', 'ftime', 'date', 'acceptTime', 'AcceptTime']
    for (const key of timeKeys) {
        if (item[key]) return item[key]
    }
    return ''
}

/**
 * 获取物流内容
 * @param {Object|string} item - 物流项
 * @returns {string} 内容字符串
 */
const getExpressContext = (item) => {
    if (typeof item === 'string') return item
    const contextKeys = ['context', 'content', 'message', 'status', 'acceptAddress', 'AcceptAddress', 'remark']
    for (const key of contextKeys) {
        if (item[key]) return item[key]
    }
    return JSON.stringify(item)
}

/**
 * 获取订单列表
 */
const fetchOrderList = async () => {
    loading.value = true
    try {
        const params = {
            page: currentPage.value,
            per_page: pageSize.value
        }
        
        if (searchOrderNo.value) {
            params.order_no = searchOrderNo.value
        }
        
        const res = await getOrderList(params)
        
        if (res.status === 200 && res.orders) {
            orderList.value = res.orders
            total.value = res.total || 0
        } else {
            orderList.value = []
            total.value = 0
        }
    } catch (error) {
        console.error('获取订单列表失败:', error)
        showToastMessage('error', '获取失败', '获取订单列表失败，请稍后重试')
        orderList.value = []
        total.value = 0
    } finally {
        loading.value = false
    }
}

/**
 * 搜索订单
 */
const handleSearch = () => {
    currentPage.value = 1
    fetchOrderList()
}

/**
 * 清除搜索
 */
const clearSearch = () => {
    searchOrderNo.value = ''
    currentPage.value = 1
    fetchOrderList()
}

/**
 * 筛选状态变化
 */
const handleFilterChange = () => {
    currentPage.value = 1
    fetchOrderList()
}

/**
 * 切换页码
 * @param {number} page - 页码
 */
const changePage = (page) => {
    currentPage.value = page
    fetchOrderList()
}

/**
 * 查看订单详情
 * @param {Object} order - 订单对象
 */
const handleViewDetail = async (order) => {
    showDetailModal.value = true
    try {
        const res = await getOrderDetail(order.order_no)
        if (res.status === 200) {
            currentOrder.value = res.order || {}
            orderDetails.value = res.order?.order_details || []
        } else {
            showToastMessage('error', '获取失败', res.message || '获取订单详情失败')
            currentOrder.value = {}
            orderDetails.value = []
        }
    } catch (error) {
        console.error('获取订单详情失败:', error)
        showToastMessage('error', '获取失败', '获取订单详情失败，请稍后重试')
        currentOrder.value = {}
        orderDetails.value = []
    }
}

/**
 * 关闭详情弹窗
 */
const closeDetailModal = () => {
    showDetailModal.value = false
    currentOrder.value = {}
    orderDetails.value = []
}

/**
 * 查看物流信息
 * @param {Object} order - 订单对象
 */
const handleViewExpress = async (order) => {
    showExpressModal.value = true
    try {
        const res = await getOrderExpress(order.order_no)
        if (res.status === 200 && res.express) {
            expressInfo.value = res.express
        } else {
            expressInfo.value = null
        }
    } catch (error) {
        console.error('获取物流信息失败:', error)
        showToastMessage('error', '获取失败', '获取物流信息失败，请稍后重试')
        expressInfo.value = null
    }
}

/**
 * 关闭物流弹窗
 */
const closeExpressModal = () => {
    showExpressModal.value = false
    expressInfo.value = null
}

/**
 * 显示提示消息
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
 * 隐藏提示消息
 */
const hideToast = () => {
    showToast.value = false
    if (toastTimer) {
        clearTimeout(toastTimer)
        toastTimer = null
    }
}

onMounted(() => {
    fetchOrderList()
})
</script>

<style scoped>
* {
    margin: 0;
    padding: 0;
    box-sizing: border-box;
}

.order-list-content {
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

.header-actions {
    display: flex;
    align-items: center;
    gap: 12px;
}

.filter-group {
    display: flex;
    align-items: center;
}

.filter-select {
    padding: 10px 36px 10px 16px;
    border: 2px solid #e0e0e0;
    border-radius: 8px;
    font-size: 14px;
    background: #fff;
    cursor: pointer;
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    appearance: none;
    background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='12' height='12' viewBox='0 0 12 12'%3E%3Cpath fill='%23666' d='M6 8L1 3h10z'/%3E%3C/svg%3E");
    background-repeat: no-repeat;
    background-position: right 14px center;
}

.filter-select:focus {
    outline: none;
    border-color: #3498db;
    box-shadow: 0 0 0 3px rgba(52, 152, 219, 0.1);
}

.search-box {
    display: flex;
    gap: 10px;
}

.search-input {
    padding: 10px 16px;
    border: 2px solid #e0e0e0;
    border-radius: 8px;
    font-size: 14px;
    width: 220px;
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    background: #fff;
}

.search-input:focus {
    outline: none;
    border-color: #3498db;
    box-shadow: 0 0 0 3px rgba(52, 152, 219, 0.1);
}

.search-input::placeholder {
    color: #999;
}

.search-btn {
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
}

.search-btn:hover {
    background: linear-gradient(135deg, #2980b9 0%, #3498db 100%);
    box-shadow: 0 6px 16px rgba(52, 152, 219, 0.4);
    transform: translateY(-2px);
}

.search-btn:active {
    transform: translateY(0);
    box-shadow: 0 2px 8px rgba(52, 152, 219, 0.3);
}

.clear-btn {
    padding: 10px 16px;
    background: linear-gradient(135deg, #ff6b6b 0%, #ee5a5a 100%);
    color: white;
    border: none;
    border-radius: 8px;
    font-size: 14px;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    box-shadow: 0 4px 12px rgba(255, 107, 107, 0.3);
    margin-left: -40px;
    margin-right: 10px;
}

.clear-btn:hover {
    background: linear-gradient(135deg, #ee5a5a 0%, #ff6b6b 100%);
    box-shadow: 0 6px 16px rgba(255, 107, 107, 0.4);
    transform: translateY(-2px);
}

.clear-btn:active {
    transform: translateY(0);
    box-shadow: 0 2px 8px rgba(255, 107, 107, 0.3);
}

.table-container {
    flex: 1;
    background-color: white;
    border-radius: 8px;
    box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
    overflow: auto;
}

.order-table {
    width: 100%;
    border-collapse: collapse;
}

.order-table thead th {
    background-color: #f8f9fa;
    padding: 15px 12px;
    text-align: left;
    font-size: 14px;
    font-weight: 600;
    color: #333;
    border-bottom: 2px solid #e0e0e0;
}

.order-table tbody tr {
    height: 50px;
}

.order-table tbody td {
    padding: 14px 12px;
    font-size: 14px;
    color: #555;
    border-bottom: 1px solid #f0f0f0;
    height: 50px;
}

.order-table tbody tr:hover {
    background-color: #fafafa;
}

.order-no {
    font-family: 'Courier New', monospace;
    font-weight: 600;
    color: #333;
}

.price {
    color: #e74c3c;
    font-weight: 600;
}

.address-cell {
    max-width: 200px;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
}

.status-tag {
    display: inline-block;
    padding: 4px 12px;
    border-radius: 12px;
    font-size: 12px;
    font-weight: 600;
}

.status-pending {
    background-color: #fff3cd;
    color: #856404;
}

.status-waiting {
    background-color: #d1ecf1;
    color: #0c5460;
}

.status-shipping {
    background-color: #cce5ff;
    color: #004085;
}

.status-review {
    background-color: #d4edda;
    color: #155724;
}

.status-completed {
    background-color: #d4edda;
    color: #28a745;
}

.status-refunding {
    background-color: #f8d7da;
    color: #721c24;
}

.status-refunded {
    background-color: #e2e3e5;
    color: #383d41;
}

.status-returned {
    background-color: #fff5f5;
    color: #c53030;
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

.detail-btn {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    box-shadow: 0 4px 10px rgba(102, 126, 234, 0.35);
}

.detail-btn:hover {
    background: linear-gradient(135deg, #764ba2 0%, #667eea 100%);
    box-shadow: 0 6px 14px rgba(102, 126, 234, 0.45);
    transform: translateY(-2px);
}

.detail-btn:active {
    transform: translateY(0);
    box-shadow: 0 2px 6px rgba(102, 126, 234, 0.3);
}

.express-btn {
    background: linear-gradient(135deg, #00b894 0%, #00a085 100%);
    color: white;
    box-shadow: 0 4px 10px rgba(0, 184, 148, 0.35);
}

.express-btn:hover {
    background: linear-gradient(135deg, #00a085 0%, #00b894 100%);
    box-shadow: 0 6px 14px rgba(0, 184, 148, 0.45);
    transform: translateY(-2px);
}

.express-btn:active {
    transform: translateY(0);
    box-shadow: 0 2px 6px rgba(0, 184, 148, 0.3);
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
    background-color: rgba(15, 23, 42, 0.6);
    backdrop-filter: blur(8px);
    display: flex;
    justify-content: center;
    align-items: center;
    z-index: 1000;
}

.modal-content {
    background: linear-gradient(145deg, #ffffff 0%, #f8fafc 100%);
    border-radius: 20px;
    width: 550px;
    max-width: 90%;
    box-shadow: 
        0 25px 50px -12px rgba(0, 0, 0, 0.25),
        0 0 0 1px rgba(255, 255, 255, 0.1) inset;
    animation: modalSlideIn 0.4s cubic-bezier(0.34, 1.56, 0.64, 1);
}

@keyframes modalSlideIn {
    from {
        opacity: 0;
        transform: translateY(-30px) scale(0.95);
    }
    to {
        opacity: 1;
        transform: translateY(0) scale(1);
    }
}

.modal-content.detail-modal {
    width: 650px;
}

.modal-content.express-modal {
    width: 600px;
}

.modal-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 20px 24px;
    border-bottom: 1px solid rgba(0, 0, 0, 0.06);
    position: relative;
}

.modal-header::before {
    content: '';
    position: absolute;
    top: 0;
    left: 24px;
    right: 24px;
    height: 3px;
    background: linear-gradient(90deg, #8b5cf6, #6366f1, #3b82f6);
    border-radius: 0 0 3px 3px;
}

.modal-header h3 {
    font-size: 18px;
    font-weight: 600;
    color: #1e293b;
    margin: 0;
    display: flex;
    align-items: center;
    gap: 8px;
}

.modal-close {
    background: none;
    border: none;
    font-size: 22px;
    color: #94a3b8;
    cursor: pointer;
    padding: 4px;
    line-height: 1;
    transition: all 0.3s cubic-bezier(0.34, 1.56, 0.64, 1);
    border-radius: 8px;
    display: flex;
    align-items: center;
    justify-content: center;
}

.modal-close:hover {
    color: #ef4444;
    transform: rotate(90deg);
    background: rgba(239, 68, 68, 0.1);
}

.modal-body {
    padding: 25px 30px;
    max-height: 60vh;
    overflow-y: auto;
}

.detail-section {
    margin-bottom: 24px;
}

.detail-section:last-child {
    margin-bottom: 0;
}

.section-title {
    font-size: 15px;
    font-weight: 600;
    color: #333;
    margin-bottom: 16px;
    padding-bottom: 8px;
    border-bottom: 2px solid #e0e0e0;
}

.detail-grid {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 16px;
}

.detail-item {
    display: flex;
    align-items: flex-start;
    gap: 8px;
}

.detail-item.full-width {
    grid-column: 1 / -1;
}

.detail-item .label {
    font-size: 14px;
    color: #666;
    flex-shrink: 0;
    min-width: 80px;
}

.detail-item .value {
    font-size: 14px;
    color: #333;
    word-break: break-all;
}

.goods-list {
    display: flex;
    flex-direction: column;
    gap: 12px;
}

.goods-item {
    padding: 12px 16px;
    background: #f8f9fa;
    border-radius: 8px;
    display: flex;
    align-items: center;
    gap: 16px;
}

.goods-image {
    width: 60px;
    height: 60px;
    border-radius: 6px;
    overflow: hidden;
    flex-shrink: 0;
    background: #e8e8e8;
}

.goods-image img {
    width: 100%;
    height: 100%;
    object-fit: cover;
}

.goods-image-placeholder {
    display: flex;
    align-items: center;
    justify-content: center;
    color: #999;
    font-size: 12px;
}

.goods-info {
    flex: 1;
    display: flex;
    flex-direction: column;
    gap: 4px;
}

.goods-name {
    font-size: 14px;
    color: #333;
    font-weight: 500;
}

.goods-number {
    font-size: 13px;
    color: #666;
}

.goods-price {
    display: flex;
    flex-direction: column;
    align-items: flex-end;
    gap: 4px;
}

.unit-price {
    font-size: 13px;
    color: #666;
}

.total-price {
    font-size: 14px;
    color: #e74c3c;
    font-weight: 600;
}

.order-no-text {
    font-family: 'Courier New', monospace;
    font-weight: 600;
}

.highlight-time {
    color: #10b981;
    font-weight: 500;
}

.cancel-time {
    color: #ef4444;
    font-weight: 500;
}

.express-content {
    display: flex;
    flex-direction: column;
    gap: 20px;
}

.express-header {
    display: flex;
    flex-direction: column;
    gap: 12px;
    padding: 16px;
    background: #f8f9fa;
    border-radius: 8px;
}

.express-company,
.express-no {
    display: flex;
    align-items: center;
    gap: 8px;
}

.express-header .label {
    font-size: 14px;
    color: #666;
}

.express-header .value {
    font-size: 14px;
    color: #333;
    font-weight: 500;
}

.express-header .value.highlight {
    color: #3498db;
    font-weight: 600;
}

.express-timeline {
    padding: 16px;
    background: #f8f9fa;
    border-radius: 8px;
}

.timeline-title {
    font-size: 14px;
    font-weight: 600;
    color: #333;
    margin-bottom: 16px;
}

.timeline-list {
    position: relative;
    padding-left: 24px;
}

.timeline-list::before {
    content: '';
    position: absolute;
    left: 6px;
    top: 8px;
    bottom: 8px;
    width: 2px;
    background: linear-gradient(to bottom, #3498db, #e0e0e0);
    border-radius: 1px;
}

.timeline-item {
    position: relative;
    padding-bottom: 20px;
}

.timeline-item:last-child {
    padding-bottom: 0;
}

.timeline-dot {
    position: absolute;
    left: -20px;
    top: 4px;
    width: 12px;
    height: 12px;
    border-radius: 50%;
    background: #e0e0e0;
    border: 2px solid #fff;
    box-shadow: 0 0 0 2px #e0e0e0;
}

.timeline-item.is-latest .timeline-dot {
    background: #3498db;
    box-shadow: 0 0 0 2px #3498db, 0 0 8px rgba(52, 152, 219, 0.5);
}

.timeline-info {
    display: flex;
    flex-direction: column;
    gap: 4px;
}

.timeline-time {
    font-size: 12px;
    color: #999;
}

.timeline-item.is-latest .timeline-time {
    color: #3498db;
    font-weight: 500;
}

.timeline-context {
    font-size: 13px;
    color: #666;
    line-height: 1.5;
}

.timeline-item.is-latest .timeline-context {
    color: #333;
    font-weight: 500;
}

.express-time {
    display: flex;
    align-items: center;
    gap: 8px;
    padding-top: 12px;
    border-top: 1px solid #e0e0e0;
}

.express-time .label {
    font-size: 13px;
    color: #999;
}

.express-time .value {
    font-size: 13px;
    color: #666;
}

.express-empty {
    text-align: center;
    padding: 40px 20px;
    color: #999;
}

.modal-footer {
    display: flex;
    justify-content: flex-end;
    gap: 12px;
    padding: 18px 30px;
    border-top: 1px solid #e0e0e0;
}

.btn-cancel {
    padding: 12px 28px;
    background: linear-gradient(135deg, #ffffff 0%, #f8f9fa 100%);
    border: 2px solid #e0e0e0;
    border-radius: 10px;
    font-size: 14px;
    font-weight: 600;
    color: #666;
    cursor: pointer;
    transition: all 0.3s cubic-bezier(0.34, 1.56, 0.64, 1);
    box-shadow: 0 2px 6px rgba(0, 0, 0, 0.08);
}

.btn-cancel:hover {
    background: linear-gradient(135deg, #f8f9fa 0%, #e8e8e8 100%);
    border-color: #d0d0d0;
    color: #333;
    transform: translateY(-2px);
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.12);
}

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
    border-radius: 0 0 12px 12px;
}

.progress-bar {
    height: 100%;
    transform-origin: left center;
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
    from { transform: scaleX(1); }
    to { transform: scaleX(0); }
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

@media (max-width: 768px) {
    .page-header {
        flex-direction: column;
        gap: 15px;
        align-items: flex-start;
    }
    
    .header-actions {
        width: 100%;
        flex-wrap: wrap;
    }
    
    .search-input {
        width: 180px;
    }
    
    .order-table thead th,
    .order-table tbody td {
        padding: 10px 8px;
        font-size: 12px;
    }
    
    .pagination {
        flex-direction: column;
        gap: 15px;
    }
    
    .detail-grid {
        grid-template-columns: 1fr;
    }
}
</style>
