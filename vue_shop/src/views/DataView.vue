<template>
    <div class="data-view-container">
        <div class="page-header">
            <h2 class="page-title">数据分析</h2>
            <div class="time-filter">
                <button 
                    v-for="period in timePeriods" 
                    :key="period.value"
                    class="period-btn"
                    :class="{ active: selectedPeriod === period.value }"
                    @click="changePeriod(period.value)"
                >
                    {{ period.label }}
                </button>
            </div>
        </div>

        <div class="stats-overview">
            <div class="stat-card sales">
                <div class="stat-icon">
                    <svg viewBox="0 0 24 24" width="32" height="32" stroke="currentColor" stroke-width="2" fill="none">
                        <line x1="12" y1="1" x2="12" y2="23"></line>
                        <path d="M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6"></path>
                    </svg>
                </div>
                <div class="stat-info">
                    <span class="stat-label">总销售额</span>
                    <span class="stat-value">{{ formatMoney(overviewData.total_sales) }}</span>
                    <span class="stat-trend" :class="overviewData.sales_trend >= 0 ? 'up' : 'down'">
                        {{ overviewData.sales_trend >= 0 ? '↑' : '↓' }} {{ Math.abs(overviewData.sales_trend) }}%
                        <span class="trend-label">较上期</span>
                    </span>
                </div>
            </div>
            <div class="stat-card orders">
                <div class="stat-icon">
                    <svg viewBox="0 0 24 24" width="32" height="32" stroke="currentColor" stroke-width="2" fill="none">
                        <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path>
                        <polyline points="14 2 14 8 20 8"></polyline>
                        <line x1="16" y1="13" x2="8" y2="13"></line>
                        <line x1="16" y1="17" x2="8" y2="17"></line>
                    </svg>
                </div>
                <div class="stat-info">
                    <span class="stat-label">订单总数</span>
                    <span class="stat-value">{{ formatNumber(overviewData.total_orders) }}</span>
                    <span class="stat-trend" :class="overviewData.orders_trend >= 0 ? 'up' : 'down'">
                        {{ overviewData.orders_trend >= 0 ? '↑' : '↓' }} {{ Math.abs(overviewData.orders_trend) }}%
                        <span class="trend-label">较上期</span>
                    </span>
                </div>
            </div>
            <div class="stat-card users">
                <div class="stat-icon">
                    <svg viewBox="0 0 24 24" width="32" height="32" stroke="currentColor" stroke-width="2" fill="none">
                        <path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"></path>
                        <circle cx="9" cy="7" r="4"></circle>
                        <path d="M23 21v-2a4 4 0 0 0-3-3.87"></path>
                        <path d="M16 3.13a4 4 0 0 1 0 7.75"></path>
                    </svg>
                </div>
                <div class="stat-info">
                    <span class="stat-label">新增用户</span>
                    <span class="stat-value">{{ formatNumber(overviewData.new_users) }}</span>
                    <span class="stat-trend" :class="overviewData.users_trend >= 0 ? 'up' : 'down'">
                        {{ overviewData.users_trend >= 0 ? '↑' : '↓' }} {{ Math.abs(overviewData.users_trend) }}%
                        <span class="trend-label">较上期</span>
                    </span>
                </div>
            </div>
            <div class="stat-card conversion">
                <div class="stat-icon">
                    <svg viewBox="0 0 24 24" width="32" height="32" stroke="currentColor" stroke-width="2" fill="none">
                        <polyline points="22 12 18 12 15 21 9 3 6 12 2 12"></polyline>
                    </svg>
                </div>
                <div class="stat-info">
                    <span class="stat-label">转化率</span>
                    <span class="stat-value">{{ overviewData.conversion_rate }}%</span>
                    <span class="stat-trend" :class="overviewData.conversion_trend >= 0 ? 'up' : 'down'">
                        {{ overviewData.conversion_trend >= 0 ? '↑' : '↓' }} {{ Math.abs(overviewData.conversion_trend) }}%
                        <span class="trend-label">较上期</span>
                    </span>
                </div>
            </div>
        </div>

        <div class="charts-row">
            <div class="chart-panel sales-trend">
                <div class="panel-header">
                    <h3>销售趋势</h3>
                    <div class="chart-legend">
                        <span class="legend-item">
                            <span class="legend-dot sales"></span>
                            销售额
                        </span>
                        <span class="legend-item">
                            <span class="legend-dot orders"></span>
                            订单数
                        </span>
                    </div>
                </div>
                <div class="chart-body">
                    <div class="line-chart" v-if="salesTrendData.length > 0">
                        <div class="chart-y-axis">
                            <span v-for="(tick, index) in yAxisTicks" :key="index">{{ formatChartValue(tick) }}</span>
                        </div>
                        <div class="chart-content">
                            <div class="chart-grid">
                                <div class="grid-line" v-for="index in 5" :key="index"></div>
                            </div>
                            <div class="chart-bars">
                                <div 
                                    v-for="(item, index) in salesTrendData" 
                                    :key="index"
                                    class="bar-group"
                                >
                                    <div class="bar sales-bar" :style="{ height: getBarHeight(item.sales, maxSales) + '%' }">
                                        <span class="bar-tooltip">{{ formatMoney(item.sales) }}</span>
                                    </div>
                                    <div class="bar orders-bar" :style="{ height: getBarHeight(item.orders * salesOrderRatio, maxSales) + '%' }">
                                        <span class="bar-tooltip">{{ item.orders }}单</span>
                                    </div>
                                </div>
                            </div>
                            <div class="chart-x-axis">
                                <span v-for="(item, index) in salesTrendData" :key="index">{{ item.label }}</span>
                            </div>
                        </div>
                    </div>
                    <div class="empty-chart" v-else>
                        <span>暂无数据</span>
                    </div>
                </div>
            </div>

            <div class="chart-panel order-status">
                <div class="panel-header">
                    <h3>订单状态分布</h3>
                </div>
                <div class="chart-body">
                    <div class="pie-chart" v-if="orderStatusData.length > 0">
                        <svg viewBox="0 0 200 200" class="pie-svg">
                            <g transform="translate(100, 100)">
                                <path 
                                    v-for="(segment, index) in pieSegments" 
                                    :key="index"
                                    :d="segment.path"
                                    :fill="segment.color"
                                    class="pie-segment"
                                    @mouseenter="hoveredSegment = index"
                                    @mouseleave="hoveredSegment = null"
                                />
                            </g>
                        </svg>
                        <div class="pie-center">
                            <span class="center-value">{{ totalOrders }}</span>
                            <span class="center-label">总订单</span>
                        </div>
                    </div>
                    <div class="status-legend">
                        <div 
                            v-for="(item, index) in orderStatusData" 
                            :key="index"
                            class="status-item"
                            :class="{ highlighted: hoveredSegment === index }"
                            @mouseenter="hoveredSegment = index"
                            @mouseleave="hoveredSegment = null"
                        >
                            <span class="status-dot" :style="{ backgroundColor: item.color }"></span>
                            <span class="status-name">{{ item.name }}</span>
                            <span class="status-count">{{ item.count }}</span>
                            <span class="status-percent">{{ getPercent(item.count, totalOrders) }}%</span>
                        </div>
                    </div>
                </div>
            </div>
        </div>

        <div class="charts-row">
            <div class="chart-panel category-sales">
                <div class="panel-header">
                    <h3>分类销售排行</h3>
                </div>
                <div class="chart-body">
                    <div class="horizontal-bars" v-if="categorySalesData.length > 0">
                        <div 
                            v-for="(item, index) in categorySalesData" 
                            :key="index"
                            class="h-bar-item"
                        >
                            <div class="h-bar-label">
                                <span class="rank" :class="getRankClass(index)">{{ index + 1 }}</span>
                                <span class="category-name">{{ item.name }}</span>
                            </div>
                            <div class="h-bar-track">
                                <div class="h-bar-fill" :style="{ width: getBarWidth(item.sales, maxCategorySales) + '%' }">
                                    <span class="h-bar-value">{{ formatMoney(item.sales) }}</span>
                                </div>
                            </div>
                            <span class="h-bar-count">{{ item.count }}件</span>
                        </div>
                    </div>
                    <div class="empty-chart" v-else>
                        <span>暂无数据</span>
                    </div>
                </div>
            </div>

            <div class="chart-panel hot-products">
                <div class="panel-header">
                    <h3>热销商品 TOP 5</h3>
                </div>
                <div class="chart-body">
                    <div class="product-list" v-if="hotProductsData.length > 0">
                        <div 
                            v-for="(item, index) in hotProductsData" 
                            :key="index"
                            class="product-item"
                        >
                            <div class="product-rank" :class="getRankClass(index)">{{ index + 1 }}</div>
                            <div class="product-image">
                                <img :src="item.image || defaultImage" :alt="item.name">
                            </div>
                            <div class="product-info">
                                <span class="product-name">{{ item.name }}</span>
                                <span class="product-category">{{ item.category }}</span>
                            </div>
                            <div class="product-stats">
                                <span class="sales-count">{{ item.sales_count }}件</span>
                                <span class="sales-amount">{{ formatMoney(item.sales_amount) }}</span>
                            </div>
                        </div>
                    </div>
                    <div class="empty-chart" v-else>
                        <span>暂无数据</span>
                    </div>
                </div>
            </div>
        </div>

        <div class="charts-row single">
            <div class="chart-panel recent-orders">
                <div class="panel-header">
                    <h3>最近订单</h3>
                    <router-link to="/menu/orders/order_list" class="view-all">查看全部</router-link>
                </div>
                <div class="chart-body">
                    <table class="orders-table" v-if="recentOrdersData.length > 0">
                        <thead>
                            <tr>
                                <th>订单号</th>
                                <th>用户</th>
                                <th>商品</th>
                                <th>金额</th>
                                <th>状态</th>
                                <th>时间</th>
                            </tr>
                        </thead>
                        <tbody>
                            <tr v-for="(order, index) in recentOrdersData" :key="index">
                                <td class="order-no">{{ order.order_no }}</td>
                                <td>{{ order.user_name }}</td>
                                <td class="goods-name">{{ order.goods_name }}</td>
                                <td class="amount">{{ formatMoney(order.amount) }}</td>
                                <td>
                                    <span class="status-tag" :class="getStatusClass(order.status)">
                                        {{ order.status_name }}
                                    </span>
                                </td>
                                <td class="time">{{ order.created_at }}</td>
                            </tr>
                        </tbody>
                    </table>
                    <div class="empty-chart" v-else>
                        <span>暂无订单数据</span>
                    </div>
                </div>
            </div>
        </div>
    </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { getAnalysisOverview, getSalesTrend, getOrderStatus, getCategorySales, getHotProducts, getRecentOrders } from '../api/index'

const defaultImage = 'data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSI0MCIgaGVpZ2h0PSI0MCIgdmlld0JveD0iMCAwIDI0IDI0IiBmaWxsPSJub25lIiBzdHJva2U9IiNjY2MiIHN0cm9rZS13aWR0aD0iMiI+PHJlY3QgeD0iMyIgeT0iMyIgd2lkdGg9IjE4IiBoZWlnaHQ9IjE4IiByeD0iMiIgcnk9IjIiPjwvcmVjdD48Y2lyY2xlIGN4PSI4LjUiIGN5PSI4LjUiIHI9IjEuNSI+PC9jaXJjbGU+PHBvbHlsaW5lIHBvaW50cz0iMjEgMTUgMTYgMTAgNSAyMSI+PC9wb2x5bGluZT48L3N2Zz4='

const timePeriods = [
    { label: '今日', value: 'day' },
    { label: '本周', value: 'week' },
    { label: '本月', value: 'month' },
    { label: '本年', value: 'year' }
]

const selectedPeriod = ref('month')
const hoveredSegment = ref(null)

const overviewData = ref({
    total_sales: 0,
    sales_trend: 0,
    total_orders: 0,
    orders_trend: 0,
    new_users: 0,
    users_trend: 0,
    conversion_rate: 0,
    conversion_trend: 0
})

const salesTrendData = ref([])
const orderStatusData = ref([])
const categorySalesData = ref([])
const hotProductsData = ref([])
const recentOrdersData = ref([])

const maxSales = computed(() => {
    if (salesTrendData.value.length === 0) return 1
    return Math.max(...salesTrendData.value.map(item => item.sales))
})

const salesOrderRatio = computed(() => {
    if (salesTrendData.value.length === 0) return 1
    const maxOrders = Math.max(...salesTrendData.value.map(item => item.orders))
    return maxOrders > 0 ? maxSales.value / maxOrders : 1
})

const yAxisTicks = computed(() => {
    const max = maxSales.value
    return [max, max * 0.75, max * 0.5, max * 0.25, 0]
})

const maxCategorySales = computed(() => {
    if (categorySalesData.value.length === 0) return 1
    return Math.max(...categorySalesData.value.map(item => item.sales))
})

const totalOrders = computed(() => {
    return orderStatusData.value.reduce((sum, item) => sum + item.count, 0)
})

const pieSegments = computed(() => {
    if (orderStatusData.value.length === 0 || totalOrders.value === 0) return []
    
    let currentAngle = -90
    const segments = []
    const radius = 80
    const innerRadius = 50
    
    orderStatusData.value.forEach(item => {
        const percentage = item.count / totalOrders.value
        const angle = percentage * 360
        const startAngle = currentAngle
        const endAngle = currentAngle + angle
        
        const startRad = (startAngle * Math.PI) / 180
        const endRad = (endAngle * Math.PI) / 180
        
        const x1 = Math.cos(startRad) * radius
        const y1 = Math.sin(startRad) * radius
        const x2 = Math.cos(endRad) * radius
        const y2 = Math.sin(endRad) * radius
        
        const x3 = Math.cos(endRad) * innerRadius
        const y3 = Math.sin(endRad) * innerRadius
        const x4 = Math.cos(startRad) * innerRadius
        const y4 = Math.sin(startRad) * innerRadius
        
        const largeArc = angle > 180 ? 1 : 0
        
        const path = `M ${x1} ${y1} A ${radius} ${radius} 0 ${largeArc} 1 ${x2} ${y2} L ${x3} ${y3} A ${innerRadius} ${innerRadius} 0 ${largeArc} 0 ${x4} ${y4} Z`
        
        segments.push({
            path,
            color: item.color
        })
        
        currentAngle = endAngle
    })
    
    return segments
})

const formatMoney = (value) => {
    if (value === null || value === undefined) return '¥0'
    return '¥' + Number(value).toLocaleString('zh-CN', { minimumFractionDigits: 0, maximumFractionDigits: 2 })
}

const formatNumber = (value) => {
    if (value === null || value === undefined) return '0'
    return Number(value).toLocaleString('zh-CN')
}

const formatChartValue = (value) => {
    if (value >= 10000) {
        return (value / 10000).toFixed(1) + 'w'
    }
    return Math.round(value)
}

const getBarHeight = (value, max) => {
    if (max === 0) return 0
    return Math.max((value / max) * 100, 2)
}

const getBarWidth = (value, max) => {
    if (max === 0) return 0
    return Math.max((value / max) * 100, 5)
}

const getPercent = (value, total) => {
    if (total === 0) return 0
    return ((value / total) * 100).toFixed(1)
}

const getRankClass = (index) => {
    if (index === 0) return 'gold'
    if (index === 1) return 'silver'
    if (index === 2) return 'bronze'
    return ''
}

const getStatusClass = (status) => {
    const statusMap = {
        'pending': 'status-pending',
        'paid': 'status-paid',
        'shipping': 'status-shipping',
        'completed': 'status-completed',
        'cancelled': 'status-cancelled'
    }
    return statusMap[status] || ''
}

const changePeriod = async (period) => {
    selectedPeriod.value = period
    await fetchAllData()
}

const fetchAllData = async () => {
    await Promise.all([
        fetchOverviewData(),
        fetchSalesTrend(),
        fetchOrderStatus(),
        fetchCategorySales(),
        fetchHotProducts(),
        fetchRecentOrders()
    ])
}

const fetchOverviewData = async () => {
    try {
        const res = await getAnalysisOverview({ period: selectedPeriod.value })
        if (res.data) {
            // 后端直接返回对象格式
            overviewData.value = {
                total_sales: res.data.total_sales || 0,
                sales_trend: res.data.sales_trend || 0,
                total_orders: res.data.total_orders || 0,
                orders_trend: res.data.orders_trend || 0,
                new_users: res.data.new_users || 0,
                users_trend: res.data.users_trend || 0,
                conversion_rate: res.data.conversion_rate || 0,
                conversion_trend: res.data.conversion_trend || 0
            }
        }
    } catch (error) {
        console.error('获取概览数据失败:', error)
    }
}

const fetchSalesTrend = async () => {
    try {
        const res = await getSalesTrend({ period: selectedPeriod.value })
        if (res.data) {
            salesTrendData.value = res.data
        }
    } catch (error) {
        console.error('获取销售趋势失败:', error)
    }
}

const fetchOrderStatus = async () => {
    try {
        const res = await getOrderStatus({ period: selectedPeriod.value })
        if (res.data && Array.isArray(res.data)) {
            // 后端直接返回名称和颜色
            orderStatusData.value = res.data
        }
    } catch (error) {
        console.error('获取订单状态分布失败:', error)
    }
}

const fetchCategorySales = async () => {
    try {
        const res = await getCategorySales({ period: selectedPeriod.value, limit: 8 })
        if (res.data) {
            categorySalesData.value = res.data
        }
    } catch (error) {
        console.error('获取分类销售数据失败:', error)
    }
}

const fetchHotProducts = async () => {
    try {
        const res = await getHotProducts({ period: selectedPeriod.value, limit: 5 })
        if (res.data) {
            hotProductsData.value = res.data
        }
    } catch (error) {
        console.error('获取热销商品失败:', error)
    }
}

const fetchRecentOrders = async () => {
    try {
        const res = await getRecentOrders({ limit: 10 })
        if (res.data && Array.isArray(res.data)) {
            // 后端直接返回 status_name 和 created_at
            recentOrdersData.value = res.data
        }
    } catch (error) {
        console.error('获取最近订单失败:', error)
    }
}

onMounted(() => {
    fetchAllData()
})
</script>

<style scoped>
.data-view-container {
    padding: 20px;
    background-color: #f5f7fa;
    height: 100%;
    overflow: hidden;
    box-sizing: border-box;
}

.page-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 20px;
}

.page-title {
    font-size: 22px;
    font-weight: 600;
    color: #303133;
    margin: 0;
}

.time-filter {
    display: flex;
    gap: 8px;
}

.period-btn {
    padding: 8px 16px;
    border: 1px solid #dcdfe6;
    background-color: #fff;
    border-radius: 6px;
    font-size: 13px;
    color: #606266;
    cursor: pointer;
    transition: all 0.3s ease;
}

.period-btn:hover {
    border-color: #667eea;
    color: #667eea;
}

.period-btn.active {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    border-color: transparent;
    color: #fff;
}

.stats-overview {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 20px;
    margin-bottom: 20px;
}

.stat-card {
    background: #fff;
    border-radius: 12px;
    padding: 24px;
    display: flex;
    align-items: center;
    gap: 16px;
    box-shadow: 0 2px 12px rgba(0, 0, 0, 0.04);
    transition: transform 0.3s ease, box-shadow 0.3s ease;
}

.stat-card:hover {
    transform: translateY(-4px);
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.08);
}

.stat-icon {
    width: 64px;
    height: 64px;
    border-radius: 16px;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
}

.stat-card.sales .stat-icon {
    background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
    color: #fff;
}

.stat-card.orders .stat-icon {
    background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
    color: #fff;
}

.stat-card.users .stat-icon {
    background: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%);
    color: #fff;
}

.stat-card.conversion .stat-icon {
    background: linear-gradient(135deg, #fa709a 0%, #fee140 100%);
    color: #fff;
}

.stat-info {
    display: flex;
    flex-direction: column;
    gap: 4px;
}

.stat-label {
    font-size: 13px;
    color: #909399;
}

.stat-value {
    font-size: 28px;
    font-weight: 700;
    color: #303133;
}

.stat-trend {
    font-size: 12px;
    display: flex;
    align-items: center;
    gap: 4px;
}

.stat-trend.up {
    color: #67c23a;
}

.stat-trend.down {
    color: #f56c6c;
}

.trend-label {
    color: #909399;
}

.charts-row {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 20px;
    margin-bottom: 20px;
}

.charts-row.single {
    grid-template-columns: 1fr;
}

.chart-panel {
    background: #fff;
    border-radius: 12px;
    box-shadow: 0 2px 12px rgba(0, 0, 0, 0.04);
    overflow: hidden;
}

.panel-header {
    padding: 16px 20px;
    border-bottom: 1px solid #f0f0f0;
    display: flex;
    justify-content: space-between;
    align-items: center;
}

.panel-header h3 {
    font-size: 16px;
    font-weight: 600;
    color: #303133;
    margin: 0;
}

.chart-legend {
    display: flex;
    gap: 16px;
}

.legend-item {
    display: flex;
    align-items: center;
    gap: 6px;
    font-size: 12px;
    color: #909399;
}

.legend-dot {
    width: 10px;
    height: 10px;
    border-radius: 50%;
}

.legend-dot.sales {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.legend-dot.orders {
    background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
}

.view-all {
    font-size: 13px;
    color: #667eea;
    text-decoration: none;
    transition: color 0.3s ease;
}

.view-all:hover {
    color: #764ba2;
}

.chart-body {
    padding: 20px;
    min-height: 280px;
}

.line-chart {
    display: flex;
    height: 240px;
}

.chart-y-axis {
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    padding-right: 10px;
    font-size: 11px;
    color: #909399;
    text-align: right;
    min-width: 50px;
}

.chart-content {
    flex: 1;
    display: flex;
    flex-direction: column;
    position: relative;
}

.chart-grid {
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    bottom: 30px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
}

.grid-line {
    height: 1px;
    background-color: #f0f0f0;
}

.chart-bars {
    flex: 1;
    display: flex;
    align-items: flex-end;
    gap: 8px;
    padding-bottom: 30px;
}

.bar-group {
    flex: 1;
    display: flex;
    gap: 4px;
    align-items: flex-end;
    justify-content: center;
    height: 100%;
}

.bar {
    width: 16px;
    min-height: 4px;
    border-radius: 4px 4px 0 0;
    position: relative;
    transition: height 0.5s ease;
}

.sales-bar {
    background: linear-gradient(180deg, #667eea 0%, #764ba2 100%);
}

.orders-bar {
    background: linear-gradient(180deg, #4facfe 0%, #00f2fe 100%);
}

.bar-tooltip {
    position: absolute;
    bottom: 100%;
    left: 50%;
    transform: translateX(-50%);
    padding: 4px 8px;
    background: #303133;
    color: #fff;
    font-size: 11px;
    border-radius: 4px;
    white-space: nowrap;
    opacity: 0;
    visibility: hidden;
    transition: all 0.3s ease;
    margin-bottom: 8px;
}

.bar:hover .bar-tooltip {
    opacity: 1;
    visibility: visible;
}

.chart-x-axis {
    position: absolute;
    bottom: 0;
    left: 0;
    right: 0;
    display: flex;
    justify-content: space-around;
    font-size: 11px;
    color: #909399;
    padding-top: 8px;
    border-top: 1px solid #f0f0f0;
}

.pie-chart {
    display: flex;
    justify-content: center;
    align-items: center;
    position: relative;
    margin-bottom: 20px;
}

.pie-svg {
    width: 200px;
    height: 200px;
}

.pie-segment {
    transition: transform 0.3s ease;
    cursor: pointer;
}

.pie-segment:hover {
    transform: scale(1.05);
}

.pie-center {
    position: absolute;
    top: 50%;
    left: 50%;
    transform: translate(-50%, -50%);
    text-align: center;
}

.center-value {
    display: block;
    font-size: 24px;
    font-weight: 700;
    color: #303133;
}

.center-label {
    display: block;
    font-size: 12px;
    color: #909399;
}

.status-legend {
    display: flex;
    flex-wrap: wrap;
    gap: 12px;
}

.status-item {
    display: flex;
    align-items: center;
    gap: 8px;
    padding: 8px 12px;
    background: #f5f7fa;
    border-radius: 8px;
    font-size: 13px;
    transition: all 0.3s ease;
}

.status-item.highlighted {
    background: #e6f7ff;
    transform: scale(1.02);
}

.status-dot {
    width: 10px;
    height: 10px;
    border-radius: 50%;
}

.status-name {
    color: #606266;
}

.status-count {
    font-weight: 600;
    color: #303133;
}

.status-percent {
    color: #909399;
    font-size: 12px;
}

.horizontal-bars {
    display: flex;
    flex-direction: column;
    gap: 12px;
}

.h-bar-item {
    display: flex;
    align-items: center;
    gap: 12px;
}

.h-bar-label {
    display: flex;
    align-items: center;
    gap: 8px;
    min-width: 120px;
}

.rank {
    width: 24px;
    height: 24px;
    border-radius: 50%;
    background: #e4e7ed;
    color: #909399;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 12px;
    font-weight: 600;
}

.rank.gold {
    background: linear-gradient(135deg, #ffd700 0%, #ffb347 100%);
    color: #fff;
}

.rank.silver {
    background: linear-gradient(135deg, #c0c0c0 0%, #a8a8a8 100%);
    color: #fff;
}

.rank.bronze {
    background: linear-gradient(135deg, #cd7f32 0%, #b87333 100%);
    color: #fff;
}

.category-name {
    font-size: 13px;
    color: #606266;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}

.h-bar-track {
    flex: 1;
    height: 20px;
    background: #f5f7fa;
    border-radius: 10px;
    overflow: hidden;
}

.h-bar-fill {
    height: 100%;
    background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
    border-radius: 10px;
    display: flex;
    align-items: center;
    justify-content: flex-end;
    padding-right: 8px;
    min-width: 60px;
    transition: width 0.5s ease;
}

.h-bar-value {
    font-size: 11px;
    color: #fff;
    font-weight: 500;
}

.h-bar-count {
    min-width: 60px;
    text-align: right;
    font-size: 12px;
    color: #909399;
}

.product-list {
    display: flex;
    flex-direction: column;
    gap: 12px;
}

.product-item {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 12px;
    background: #f5f7fa;
    border-radius: 8px;
    transition: all 0.3s ease;
}

.product-item:hover {
    background: #e6f7ff;
}

.product-rank {
    width: 28px;
    height: 28px;
    border-radius: 50%;
    background: #e4e7ed;
    color: #909399;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 14px;
    font-weight: 700;
    flex-shrink: 0;
}

.product-rank.gold {
    background: linear-gradient(135deg, #ffd700 0%, #ffb347 100%);
    color: #fff;
}

.product-rank.silver {
    background: linear-gradient(135deg, #c0c0c0 0%, #a8a8a8 100%);
    color: #fff;
}

.product-rank.bronze {
    background: linear-gradient(135deg, #cd7f32 0%, #b87333 100%);
    color: #fff;
}

.product-image {
    width: 48px;
    height: 48px;
    border-radius: 8px;
    overflow: hidden;
    background: #fff;
    flex-shrink: 0;
}

.product-image img {
    width: 100%;
    height: 100%;
    object-fit: cover;
}

.product-info {
    flex: 1;
    min-width: 0;
}

.product-name {
    display: block;
    font-size: 14px;
    font-weight: 500;
    color: #303133;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}

.product-category {
    display: block;
    font-size: 12px;
    color: #909399;
    margin-top: 2px;
}

.product-stats {
    text-align: right;
    flex-shrink: 0;
}

.sales-count {
    display: block;
    font-size: 14px;
    font-weight: 600;
    color: #303133;
}

.sales-amount {
    display: block;
    font-size: 12px;
    color: #f5576c;
    margin-top: 2px;
}

.orders-table {
    width: 100%;
    border-collapse: collapse;
}

.orders-table thead th {
    text-align: left;
    padding: 12px 16px;
    font-size: 13px;
    font-weight: 600;
    color: #909399;
    background: #f5f7fa;
    border-bottom: 1px solid #ebeef5;
}

.orders-table tbody td {
    padding: 14px 16px;
    font-size: 13px;
    color: #606266;
    border-bottom: 1px solid #f0f0f0;
}

.orders-table tbody tr:hover {
    background: #f5f7fa;
}

.order-no {
    font-family: monospace;
    color: #667eea;
}

.goods-name {
    max-width: 200px;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}

.amount {
    font-weight: 600;
    color: #f5576c;
}

.time {
    color: #909399;
    font-size: 12px;
}

.status-tag {
    display: inline-block;
    padding: 4px 10px;
    border-radius: 12px;
    font-size: 12px;
    font-weight: 500;
}

.status-tag.status-pending {
    background: #fef0f0;
    color: #f56c6c;
}

.status-tag.status-paid {
    background: #fdf6ec;
    color: #e6a23c;
}

.status-tag.status-shipping {
    background: #ecf5ff;
    color: #409eff;
}

.status-tag.status-completed {
    background: #f0f9eb;
    color: #67c23a;
}

.status-tag.status-cancelled {
    background: #f4f4f5;
    color: #909399;
}

.empty-chart {
    display: flex;
    align-items: center;
    justify-content: center;
    height: 200px;
    color: #909399;
    font-size: 14px;
}

@media (max-width: 1400px) {
    .stats-overview {
        grid-template-columns: repeat(2, 1fr);
    }
}

@media (max-width: 1200px) {
    .charts-row {
        grid-template-columns: 1fr;
    }
}

@media (max-width: 768px) {
    .data-view-container {
        padding: 15px;
    }
    
    .page-header {
        flex-direction: column;
        gap: 12px;
        align-items: flex-start;
    }
    
    .stats-overview {
        grid-template-columns: 1fr;
    }
    
    .stat-card {
        padding: 16px;
    }
    
    .stat-value {
        font-size: 24px;
    }
    
    .chart-body {
        padding: 15px;
    }
}
</style>
