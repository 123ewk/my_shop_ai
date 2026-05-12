// API接口管理文件
// 导入请求工具和基础URL配置
import { http, default as service } from '../utils/requests'
import base from './base'

/**
 * 登录请求
 * @param {Object} data - 登录参数
 * @param {string} data.username - 用户名
 * @param {string} data.password - 密码
 * @returns {Promise} - 返回登录结果
 */
export const login = (data) => {
    return http.post(`${base.baseURL}${base.login}`, data)
}

export const verifyToken = () => {
    return http.get(`${base.baseURL}${base.verifyToken}`)
}

/**
 * 获取菜单列表
 * @param {string} type_ - 菜单类型，可选值为 'list' 或 'tree'
 * @returns {Promise} - 返回菜单列表
 */
export const getMenus = (type_) => {
    return http.get(`${base.baseURL}${base.menus}?type_=${type_}`)
}

/**
 * 注册用户
 * @param {Object} data - 注册参数
 * @param {string} data.username - 用户名
 * @param {string} data.password - 密码
 * @param {string} data.confirm_password - 确认密码
 * @param {string} data.nick_name - 昵称
 * @param {string} data.phone - 手机号
 * @param {string} data.email - 邮箱
 * @returns {Promise} - 返回注册结果
 */
export const register = (data) => {
    return http.post(`${base.baseURL}${base.register}`, data)
}

/**
 * 获取用户列表
 * @param {Object} params - 查询参数
 * @param {number} params.pnum - 页码
 * @param {number} params.psize - 每页数量
 * @returns {Promise} - 返回用户列表
 */
export const getUserList = (params) => {
    return http.get(`${base.baseURL}${base.userList}`, params)
}

export const updateUser = (id, data) => {
    return http.put(`${base.baseURL}${base.userUpdate}${id}/`, data)
}

export const deleteUser = (id) => {
    return http.delete(`${base.baseURL}${base.userDelete}${id}/`)
}

export const getUserInfo = (id) => {
    return http.get(`${base.baseURL}${base.userInfo}${id}/`)
}

/**
 * 获取当前登录用户的个人信息
 * @returns {Promise} - 返回用户信息
 */
export const getMyInfo = () => {
    return http.get(`${base.baseURL}${base.myInfo}`)
}

/**
 * 更新当前登录用户的个人信息
 * @param {Object} data - 更新参数
 * @param {string} data.nick_name - 昵称
 * @param {string} data.phone - 手机号
 * @param {string} data.email - 邮箱
 * @param {string} data.new_password - 新密码
 * @param {string} data.old_password - 原密码
 * @param {string} data.new_username - 新用户名
 * @returns {Promise} - 返回更新结果
 */
export const updateMyInfo = (data) => {
    return http.put(`${base.baseURL}${base.myInfo}`, data)
}

/**
 * 添加新用户（管理员功能）
 * @param {Object} data - 用户参数
 * @param {string} data.username - 用户名
 * @param {string} data.password - 密码
 * @param {string} data.confirm_password - 确认密码
 * @param {string} data.nick_name - 昵称
 * @param {string} data.phone - 手机号
 * @param {string} data.email - 邮箱
 * @param {number} data.team_id - 团队ID
 * @param {number} data.level - 权限等级(0或1)
 * @returns {Promise} - 返回添加结果
 */
export const addUser = (data) => {
    return http.post(`${base.baseURL}${base.addUser}`, data)
}

/**
 * 获取团队列表
 * @returns {Promise} - 返回团队列表
 */
export const getTeamList = () => {
    return http.get(`${base.baseURL}${base.teamList}`)
}

/**
 * 创建团队
 * @param {Object} data - 团队参数
 * @param {string} data.name - 团队名称
 * @param {string} data.description - 团队描述
 * @returns {Promise} - 返回创建结果
 */
export const createTeam = (data) => {
    return http.post(`${base.baseURL}${base.teamList}`, data)
}

/**
 * 获取团队列表（公开接口，用于注册页面）
 * @returns {Promise} - 返回团队列表
 */
export const getTeamListForRegister = () => {
    return http.get(`${base.baseURL}${base.teamListForRegister}`)
}

/**
 * 注册团队（已登录用户创建团队并成为超级管理员）
 * @param {Object} data - 团队参数
 * @param {string} data.name - 团队名称
 * @param {string} data.description - 团队描述
 * @returns {Promise} - 返回创建结果
 */
export const registerTeam = (data) => {
    return http.post(`${base.baseURL}${base.registerTeam}`, data)
}

/**
 * 重置用户密码（管理员功能）
 * @param {number} id - 用户ID
 * @returns {Promise} - 返回重置结果
 */
export const resPassword = (id) => {
    return http.get(`${base.baseURL}${base.myresPassword}${id}/`)
}

/**
 * 发送短信验证码
 * @param {Object} data - 验证码参数
 * @param {string} data.phone - 手机号
 * @returns {Promise} - 返回发送结果
 */
export const sendSMSCode = (data) => {
    return http.post(`${base.baseURL}${base.sendSMSCode}`, data)
}

/**
 * 重置用户密码（用户功能）
 * @param {Object} data - 重置参数
 * @param {string} data.phone - 手机号
 * @param {string} data.code - 验证码
 * @param {string} data.new_password - 新密码
 * @param {string} data.confirm_password - 确认密码
 * @returns {Promise} - 返回重置结果
 */
export const resetPassword = (data) => {
    return http.post(`${base.baseURL}${base.resetPassword}`, data)
}

/**
 * 根据用户名搜索用户（不限团队）
 * @param {string} username - 用户名
 * @returns {Promise} - 返回用户信息
 */
export const searchUserByUsername = (username) => {
    return http.get(`${base.baseURL}${base.searchUserByUsername}`, { username })
}

/**
 * 邀请用户加入团队
 * @param {Object} data - 邀请参数
 * @param {number} data.user_id - 用户ID
 * @param {number} data.level - 权限等级(0或1)
 * @returns {Promise} - 返回邀请结果
 */
export const inviteToTeam = (data) => {
    return http.post(`${base.baseURL}${base.inviteToTeam}`, data)
}

/**
 * 退出团队
 * @returns {Promise} - 返回退出结果
 */
export const leaveTeam = () => {
    return http.post(`${base.baseURL}${base.leaveTeam}`)
}

/**
 * 加入团队
 * @param {Object} data - 加入团队参数
 * @param {string} data.team_name - 团队名称
 * @returns {Promise} - 返回加入结果
 */
export const joinTeam = (data) => {
    return http.post(`${base.baseURL}${base.joinTeam}`, data)
}

/**
 * 申请加入团队
 * @param {Object} data - 申请参数
 * @param {string} data.team_name - 团队名称
 * @param {number} data.expected_level - 期望权限等级
 * @param {string} data.message - 申请留言
 * @returns {Promise} - 返回申请结果
 */
export const applyToTeam = (data) => {
    return http.post(`${base.baseURL}${base.teamInviteApply}`, data)
}

export const respondToInvite = (inviteId, data) => {
    return http.post(`${base.baseURL}${base.teamInviteRespond}${inviteId}/respond`, data)
}

export const cancelInvite = (inviteId) => {
    return http.post(`${base.baseURL}${base.teamInviteCancel}${inviteId}/cancel`)
}

export const getAvailableTeams = () => {
    return http.get(`${base.baseURL}${base.teamAvailableTeams}`)
}

export const getMyInvites = (type = 'received') => {
    return http.get(`${base.baseURL}${base.teamMyInvites}?type=${type}`)
}

/**
 * 获取未处理的邀请数量
 * @returns {Promise} - 返回未处理的邀请数量
 */
export const getPendingInviteCount = () => {
    return http.get(`${base.baseURL}${base.teamPendingCount}`)
}

/**
 * 踢出团队成员
 * @param {number} id - 用户ID
 * @returns {Promise} - 返回踢出结果
 */
export const kickFromTeam = (id) => {
    return http.post(`${base.baseURL}${base.kickFromTeam}${id}/`)
}

/**
 * 获取商品分类列表
 * @param {Object} params - 查询参数
 * @param {number} params.level - 分类层级(1-3)
 * @param {number} params.pnum - 页码
 * @param {number} params.psize - 每页数量
 * @param {number} params.lazy - 是否懒加载模式(1为是)
 * @returns {Promise} - 返回分类列表
 */
export const getGoodsClassifyList = (params) => {
    return http.get(`${base.baseURL}${base.goodsClassifyList}`, params)
}

/**
 * 获取子分类列表（懒加载）
 * @param {number} parentId - 父分类ID
 * @param {Object} params - 查询参数
 * @param {number} params.level - 分类层级(1-3)
 * @returns {Promise} - 返回子分类列表
 */
export const getGoodsClassifyChildren = (parentId, params = {}) => {
    return http.get(`${base.baseURL}${base.goodsClassifyList}`, { 
        lazy: 1, 
        parent_id: parentId,
        ...params 
    })
}

/**
 * 添加商品分类
 * @param {Object} data - 分类参数
 * @param {string} data.name - 分类名称
 * @param {number} data.level - 分类层级(1-3)
 * @param {number} data.pid - 父分类ID(可选)
 * @returns {Promise} - 返回添加结果
 */
export const addGoodsClassify = (data) => {
    return http.post(`${base.baseURL}${base.goodsClassifyAdd}`, data)
}

/**
 * 更新商品分类
 * @param {number} id - 分类ID
 * @param {Object} data - 更新参数
 * @param {string} data.name - 分类名称
 * @returns {Promise} - 返回更新结果
 */
export const updateGoodsClassify = (id, data) => {
    return http.put(`${base.baseURL}${base.goodsClassifyUpdate}${id}/`, data)
}

/**
 * 删除商品分类
 * @param {number} id - 分类ID
 * @returns {Promise} - 返回删除结果
 */
export const deleteGoodsClassify = (id) => {
    return http.delete(`${base.baseURL}${base.goodsClassifyDelete}${id}/`)
}

/**
 * 获取分类属性列表
 * @param {number} classifyId - 分类ID
 * @returns {Promise} - 返回属性列表
 */
export const getAttributeList = (classifyId) => {
    return http.get(`${base.baseURL}${base.attributeList}${classifyId}/`)
}

/**
 * 删除分类属性
 * @param {number} classifyId - 分类ID
 * @param {number} attributeId - 属性ID
 * @returns {Promise} - 返回删除结果
 */
export const deleteAttribute = (classifyId, attributeId) => {
    return http.delete(`${base.baseURL}${base.attributeDelete}${classifyId}/${attributeId}/`)
}

/**
 * 添加分类属性
 * @param {number} classifyId - 分类ID
 * @param {Object} data - 属性参数
 * @param {string} data.name - 属性名称
 * @param {string} data.value - 属性值
 * @param {string} data._type - 属性类型(static/dynamic/input)
 * @returns {Promise} - 返回添加结果
 */
export const addAttribute = (classifyId, data) => {
    return http.post(`${base.baseURL}${base.attributeList}${classifyId}/`, data)
}

/**
 * 更新分类属性
 * @param {number} classifyId - 分类ID
 * @param {number} attributeId - 属性ID
 * @param {Object} data - 更新参数
 * @param {string} data.name - 属性名称(可选)
 * @param {string} data.value - 属性值(可选)
 * @param {string} data._type - 属性类型(可选)
 * @returns {Promise} - 返回更新结果
 */
export const updateAttribute = (classifyId, attributeId, data) => {
    return http.put(`${base.baseURL}${base.attributeUpdate}${classifyId}/${attributeId}/`, data)
}

/**
 * 获取商品列表
 * @param {Object} params - 查询参数
 * @param {number} params.pnum - 页码
 * @param {number} params.psize - 每页数量
 * @param {string} params.name - 商品名称(模糊搜索)
 * @param {number} params.category_id - 分类ID
 * @param {number} params.status - 商品状态(1=上架 0=下架)
 * @param {number} params.min_price - 最低价格
 * @param {number} params.max_price - 最高价格
 * @returns {Promise} - 返回商品列表
 */
export const getGoodsList = (params) => {
    return http.get(`${base.baseURL}${base.goodsList}`, params)
}

/**
 * 获取商品详情
 * @param {number} id - 商品ID
 * @returns {Promise} - 返回商品详情
 */
export const getGoodsDetail = (id) => {
    return http.get(`${base.baseURL}${base.goodsDetail}${id}/`)
}

/**
 * 添加商品
 * @param {Object} data - 商品参数
 * @param {string} data.name - 商品名称
 * @param {string} data.subtitle - 商品副标题
 * @param {number} data.category_id - 分类ID
 * @param {number} data.price - 价格
 * @param {number} data.stock - 库存
 * @param {string} data.image - 商品图片URL
 * @param {string} data.description - 商品描述
 * @returns {Promise} - 返回添加结果
 */
export const addGoods = (data) => {
    return http.post(`${base.baseURL}${base.goodsAdd}`, data)
}

/**
 * 更新商品
 * @param {number} id - 商品ID
 * @param {Object} data - 更新参数
 * @param {string} data.name - 商品名称(可选)
 * @param {number} data.cid_three - 三级分类ID(可选)
 * @param {number} data.price - 价格(可选)
 * @param {number} data.number - 库存(可选)
 * @param {number} data.state - 商品状态(0-下架, 1-上架)(可选)
 * @param {string} data.description - 商品描述(可选)
 * @returns {Promise} - 返回更新结果
 */
export const updateGoods = (id, data) => {
    return http.post(`${base.baseURL}${base.goodsUpdate}${id}/`, data)
}

/**
 * 删除商品
 * @param {number} id - 商品ID
 * @returns {Promise} - 返回删除结果
 */
export const deleteGoods = (id) => {
    return http.delete(`${base.baseURL}${base.goodsDelete}${id}/`)
}

/**
 * 切换商品上下架状态
 * @param {number} id - 商品ID
 * @returns {Promise} - 返回操作结果
 */
export const toggleGoodsStatus = (id) => {
    return http.post(`${base.baseURL}${base.goodsToggleStatus}${id}/`)
}

/**
 * 批量操作商品
 * @param {Object} data - 批量操作参数
 * @param {Array<number>} data.goods_ids - 商品ID数组
 * @param {string} data.action - 操作类型(Batch_on=上架 Batch_off=下架 delete=删除)
 * @returns {Promise} - 返回操作结果
 */
export const batchGoodsOperation = (data) => {
    return http.post(`${base.baseURL}${base.goodsBatchOperation}`, data)
}

/**
 * 获取商品分类选项(用于筛选下拉框)
 * @returns {Promise} - 返回分类选项列表
 */
export const getGoodsCategoryOptions = () => {
    return http.get(`${base.baseURL}${base.goodsCategoryOptions}`)
}

/**
 * 上传商品图片
 * @param {number} goodsId - 商品 ID
 * @param {File} imageFile - 图片文件对象
 * @param {string} type - 图片类型（'big' 或 'small'）
 * @returns {Promise} - 返回上传结果，包含图片 URL
 */
export const uploadGoodsImage = (goodsId, imageFile, type = 'big') => {
    const formData = new FormData()
    formData.append('image', imageFile)
    formData.append('type', type)
    return service({
        method: 'post',
        url: `${base.baseURL}${base.goodsUploadImages}${goodsId}/`,
        data: formData,
        headers: {
            'Content-Type': undefined
        }
    })
}

/**
 * 删除商品图片
 * @param {number} goodsId - 商品ID
 * @param {Object} data - 删除参数
 * @param {string} data.image_url - 要删除的图片URL
 * @param {string} data.type - 图片类型：big 或 small
 * @returns {Promise} - 返回删除结果
 */
export const deleteGoodsImage = (goodsId, data) => {
    return http.delete(`${base.baseURL}${base.goodsDeleteImage}${goodsId}/`, {}, data)
}

/**
 * 获取商品属性关联列表（标记关联状态）
 * @param {number} goodsId - 商品ID
 * @returns {Promise} - 返回属性列表，每个属性包含is_linked字段
 */
export const getGoodsAttributeList = (goodsId) => {
    return http.get(`${base.baseURL}${base.goodsAttributeList}${goodsId}/`)
}

/**
 * 添加商品属性关联
 * @param {number} goodsId - 商品ID
 * @param {number} attributeId - 属性ID
 * @param {Object} data - 可选参数
 * @param {string} data.attr_value - 自定义属性值
 * @returns {Promise} - 返回关联结果
 */
export const linkGoodsAttribute = (goodsId, attributeId, data = {}) => {
    return http.post(`${base.baseURL}${base.goodsAttributeLink}${goodsId}/${attributeId}/`, data)
}

/**
 * 移除商品属性关联
 * @param {number} goodsId - 商品ID
 * @param {number} attributeId - 属性ID
 * @returns {Promise} - 返回移除结果
 */
export const unlinkGoodsAttribute = (goodsId, attributeId) => {
    return http.delete(`${base.baseURL}${base.goodsAttributeLink}${goodsId}/${attributeId}/`)
}

/**
 * 批量设置商品属性关联
 * @param {number} goodsId - 商品ID
 * @param {Array<number>} attributeIds - 要关联的属性ID数组
 * @returns {Promise} - 返回批量关联结果
 */
export const batchLinkGoodsAttributes = (goodsId, attributeIds) => {
    return http.post(`${base.baseURL}${base.goodsAttributeBatch}${goodsId}/`, { attribute_ids: attributeIds })
}

/**
 * 获取商品详情照片列表
 * @param {number} goodsId - 商品ID
 * @returns {Promise} - 返回详情照片列表
 */
export const getGoodsDetailImages = (goodsId) => {
    return http.get(`${base.baseURL}${base.goodsDetailImageList}${goodsId}/`)
}

/**
 * 上传商品详情照片
 * @param {number} goodsId - 商品ID
 * @param {File} imageFile - 图片文件对象
 * @returns {Promise} - 返回上传结果，包含图片URL和ID
 */
export const uploadGoodsDetailImage = (goodsId, imageFile) => {
    const formData = new FormData()
    formData.append('image', imageFile)
    return service({
        method: 'post',
        url: `${base.baseURL}${base.goodsDetailImageUpload}${goodsId}/`,
        data: formData,
        headers: {
            'Content-Type': undefined
        }
    })
}

/**
 * 删除商品详情照片
 * @param {number} goodsId - 商品ID
 * @param {number} imageId - 详情照片ID
 * @returns {Promise} - 返回删除结果
 */
export const deleteGoodsDetailImage = (goodsId, imageId) => {
    return http.delete(`${base.baseURL}${base.goodsDetailImageDelete}${goodsId}/${imageId}/`)
}

/**
 * 更新商品详情照片排序
 * @param {number} goodsId - 商品ID
 * @param {Array<Object>} imageOrders - 照片排序数组 [{id: 1, sort_order: 1}, ...]
 * @returns {Promise} - 返回排序结果
 */
export const sortGoodsDetailImages = (goodsId, imageOrders) => {
    return http.put(`${base.baseURL}${base.goodsDetailImageSort}${goodsId}/`, { image_orders: imageOrders })
}

/**
 * 上传富文本编辑器图片
 * @param {File} imageFile - 图片文件对象
 * @returns {Promise} - 返回上传结果，包含图片URL
 */
export const uploadEditorImage = (imageFile) => {
    const formData = new FormData()
    formData.append('image', imageFile)
    return service({
        method: 'post',
        url: `${base.baseURL}${base.editorImageUpload}`,
        data: formData,
        headers: {
            'Content-Type': undefined
        }
    })
}

/**
 * 获取订单列表
 * @param {Object} params - 查询参数
 * @param {number} params.page - 页码
 * @param {number} params.per_page - 每页数量
 * @param {string} params.order_no - 订单号（可选）
 * @returns {Promise} - 返回订单列表
 */
export const getOrderList = (params) => {
    return http.get(`${base.baseURL}${base.orderList}`, params)
}

/**
 * 获取订单详情
 * @param {string} orderNo - 订单号
 * @returns {Promise} - 返回订单详情
 */
export const getOrderDetail = (orderNo) => {
    return http.get(`${base.baseURL}${base.orderDetail}${orderNo}/`)
}

/**
 * 获取订单物流信息
 * @param {string} orderNo - 订单号
 * @returns {Promise} - 返回物流信息
 */
export const getOrderExpress = (orderNo) => {
    return http.get(`${base.baseURL}${base.orderExpress}${orderNo}/`)
}

/**
 * 获取数据分析概览数据
 * @param {Object} params - 查询参数
 * @param {string} params.period - 时间周期(today/week/month/year)
 * @returns {Promise} - 返回概览数据
 */
export const getAnalysisOverview = (params) => {
    return http.get(`${base.baseURL}${base.analysisOverview}`, params)
}

/**
 * 获取销售趋势数据
 * @param {Object} params - 查询参数
 * @param {string} params.period - 时间周期(today/week/month/year)
 * @returns {Promise} - 返回销售趋势数据
 */
export const getSalesTrend = (params) => {
    return http.get(`${base.baseURL}${base.analysisSalesTrend}`, params)
}

/**
 * 获取订单状态分布数据
 * @param {Object} params - 查询参数
 * @param {string} params.period - 时间周期(today/week/month/year)
 * @returns {Promise} - 返回订单状态分布数据
 */
export const getOrderStatus = (params) => {
    return http.get(`${base.baseURL}${base.analysisOrderStatus}`, params)
}

/**
 * 获取分类销售排行数据
 * @param {Object} params - 查询参数
 * @param {string} params.period - 时间周期(today/week/month/year)
 * @param {number} params.limit - 返回数量限制
 * @returns {Promise} - 返回分类销售排行数据
 */
export const getCategorySales = (params) => {
    return http.get(`${base.baseURL}${base.analysisCategorySales}`, params)
}

/**
 * 获取热销商品数据
 * @param {Object} params - 查询参数
 * @param {string} params.period - 时间周期(today/week/month/year)
 * @param {number} params.limit - 返回数量限制
 * @returns {Promise} - 返回热销商品数据
 */
export const getHotProducts = (params) => {
    return http.get(`${base.baseURL}${base.analysisHotProducts}`, params)
}

/**
 * 获取最近订单数据
 * @param {Object} params - 查询参数
 * @param {number} params.limit - 返回数量限制
 * @returns {Promise} - 返回最近订单数据
 */
export const getRecentOrders = (params) => {
    return http.get(`${base.baseURL}${base.analysisRecentOrders}`, params)
}

/**
 * Agent 对话
 * @param {Object} data - 请求参数
 * @param {string} data.question - 用户问题
 * @returns {Promise} - 返回 Agent 回答
 */
export const agentChat = (data) => {
    return service({
        method: 'post',
        url: `${base.baseURL}${base.agentChat}`,
        data,
        timeout: 120000,
    })
}

// 导出所有 API 接口
export default {
    login,
    verifyToken,
    getMenus,
    getUserList,
    register,
    updateUser,
    deleteUser,
    getUserInfo,
    getMyInfo,
    updateMyInfo,
    addUser,
    getTeamList,
    createTeam,
    getTeamListForRegister,
    registerTeam,
    resPassword,
    sendSMSCode,
    resetPassword,
    searchUserByUsername,
    inviteToTeam,
    leaveTeam,
    joinTeam,
    applyToTeam,
    respondToInvite,
    cancelInvite,
    getAvailableTeams,
    getMyInvites,
    getPendingInviteCount,
    kickFromTeam,
    getGoodsClassifyList,
    getGoodsClassifyChildren,
    addGoodsClassify,
    updateGoodsClassify,
    deleteGoodsClassify,
    getAttributeList,
    deleteAttribute,
    addAttribute,
    updateAttribute,
    getGoodsList,
    getGoodsDetail,
    addGoods,
    updateGoods,
    deleteGoods,
    toggleGoodsStatus,
    batchGoodsOperation,
    getGoodsCategoryOptions,
    uploadGoodsImage,
    deleteGoodsImage,
    getGoodsAttributeList,
    linkGoodsAttribute,
    unlinkGoodsAttribute,
    batchLinkGoodsAttributes,
    getGoodsDetailImages,
    uploadGoodsDetailImage,
    deleteGoodsDetailImage,
    sortGoodsDetailImages,
    uploadEditorImage,
    getOrderList,
    getOrderDetail,
    getOrderExpress,
    getAnalysisOverview,
    getSalesTrend,
    getOrderStatus,
    getCategorySales,
    getHotProducts,
    getRecentOrders,
    agentChat,
}
