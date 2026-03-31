<template>
    <div class="goods-list-content">
        <div class="content-body">
            <div class="page-header">
                <div class="header-left">
                    <h3>商品列表</h3>
                    <span class="header-desc">管理所有商品信息</span>
                </div>
                <div class="header-actions">
                    <button class="refresh-btn" @click="handleRefresh" :disabled="loading">
                        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                            <path d="M23 4v6h-6M1 20v-6h6"/>
                            <path d="M3.51 9a9 9 0 0 1 14.85-3.36L23 10M1 14l4.64 4.36A9 9 0 0 0 20.49 15"/>
                        </svg>
                        <span>刷新</span>
                    </button>
                    <button class="add-btn" @click="handleAddGoods" v-if="canWrite">
                        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                            <line x1="12" y1="5" x2="12" y2="19"/>
                            <line x1="5" y1="12" x2="19" y2="12"/>
                        </svg>
                        <span>添加商品</span>
                    </button>
                </div>
            </div>

            <div class="filter-section">
                <div class="filter-row">
                    <div class="filter-item">
                        <label class="filter-label">商品名称</label>
                        <input 
                            type="text" 
                            v-model="filterForm.name" 
                            placeholder="请输入商品名称"
                            class="filter-input"
                        >
                    </div>
                    <div class="filter-item">
                        <label class="filter-label">商品分类</label>
                        <Cascader 
                            v-model="filterForm.category" 
                            placeholder="全部分类"
                            @change="handleCategoryChange"
                        />
                    </div>
                    <div class="filter-item">
                        <label class="filter-label">商品状态</label>
                        <select v-model="filterForm.status" class="filter-select">
                            <option value="">全部状态</option>
                            <option value="1">上架</option>
                            <option value="0">下架</option>
                        </select>
                    </div>
                    <div class="filter-item wide">
                        <label class="filter-label">价格区间</label>
                        <div class="price-range">
                            <input 
                                type="number" 
                                v-model="filterForm.minPrice" 
                                placeholder="最低价"
                                class="filter-input price-input"
                            >
                            <span class="price-separator">-</span>
                            <input 
                                type="number" 
                                v-model="filterForm.maxPrice" 
                                placeholder="最高价"
                                class="filter-input price-input"
                            >
                        </div>
                    </div>
                    <div class="filter-item">
                        <label class="filter-label">促销状态</label>
                        <select v-model="filterForm.isPromote" class="filter-select">
                            <option value="">全部</option>
                            <option value="1">促销商品</option>
                            <option value="0">非促销商品</option>
                        </select>
                    </div>
                </div>
                <div class="filter-actions">
                    <button class="search-btn" @click="handleSearch">
                        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                            <circle cx="11" cy="11" r="8"/>
                            <path d="M21 21l-4.35-4.35"/>
                        </svg>
                        <span>搜索</span>
                    </button>
                    <button class="reset-btn" @click="handleReset">
                        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                            <path d="M3 12a9 9 0 1 0 9-9 9.75 9.75 0 0 0-6.74 2.74L3 8"/>
                            <path d="M3 3v5h5"/>
                        </svg>
                        <span>重置</span>
                    </button>
                </div>
            </div>

            <div class="table-container">
                <div class="loading-overlay" v-if="loading">
                    <div class="loading-spinner">
                        <div class="spinner"></div>
                        <span>加载中...</span>
                    </div>
                </div>

                <table class="goods-table">
                    <thead>
                        <tr>
                            <th class="col-checkbox">
                                <input type="checkbox" v-model="selectAll" @change="handleSelectAll">
                            </th>
                            <th class="col-image">商品图片</th>
                            <th class="col-name">商品名称</th>
                            <th class="col-category">分类</th>
                            <th class="col-price">价格</th>
                            <th class="col-stock">库存</th>
                            <th class="col-hot">权重</th>
                            <th class="col-sales">销量</th>
                            <th class="col-status">状态</th>
                            <th class="col-actions">操作</th>
                        </tr>
                    </thead>
                    <tbody v-if="goodsList.length > 0">
                        <tr v-for="item in goodsList" :key="item.id">
                            <td class="col-checkbox">
                                <input type="checkbox" v-model="selectedIds" :value="item.id">
                            </td>
                            <td class="col-image">
                                <div class="goods-image" @click="openImagePreview(item.image, item.name)">
                                    <img :src="item.image || defaultImage" :alt="item.name" @error="(e) => { e.target.src = defaultImage }">
                                    <div class="image-preview-icon">
                                        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                                            <circle cx="11" cy="11" r="8"/>
                                            <path d="M21 21l-4.35-4.35"/>
                                            <line x1="11" y1="8" x2="11" y2="14"/>
                                            <line x1="8" y1="11" x2="14" y2="11"/>
                                        </svg>
                                    </div>
                                </div>
                            </td>
                            <td class="col-name">
                                <div class="goods-name">{{ item.name }}</div>
                                <div class="goods-subtitle" v-if="item.subtitle">{{ item.subtitle }}</div>
                            </td>
                            <td class="col-category">{{ item.categoryName || '-' }}</td>
                            <td class="col-price">
                                <span class="price-symbol">¥</span>
                                <span class="price-value">{{ formatPrice(item.price) }}</span>
                            </td>
                            <td class="col-stock">
                                <span :class="getStockClass(item.stock)">{{ item.stock }}</span>
                            </td>
                            <td class="col-hot">
                                <span class="hot-value">{{ item.hot !== undefined && item.hot !== null ? item.hot : '-' }}</span>
                            </td>
                            <td class="col-sales">{{ item.sales || 0 }}</td>
                            <td class="col-status">
                                <span class="status-tag" :class="Number(item.status || item.state) === 1 ? 'status-on' : 'status-off'">
                                    {{ Number(item.status || item.state) === 1 ? '上架' : '下架' }}
                                </span>
                            </td>
                            <td class="col-actions">
                                <button class="action-btn view-btn" @click="handleView(item)" title="查看详情">
                                    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                                        <path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"/>
                                        <circle cx="12" cy="12" r="3"/>
                                    </svg>
                                </button>
                                <button class="action-btn edit-btn" @click="handleEdit(item)" v-if="canWrite" title="编辑">
                                    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                                        <path d="M11 4H4a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7"/>
                                        <path d="M18.5 2.5a2.121 2.121 0 0 1 3 3L12 15l-4 1 1-4 9.5-9.5z"/>
                                    </svg>
                                </button>
                                <button 
                                    class="action-btn status-btn" 
                                    @click="handleToggleStatus(item)" 
                                    v-if="canWrite" 
                                    :title="Number(item.status || item.state) === 1 ? '下架' : '上架'"
                                    :class="Number(item.status || item.state) === 1 ? 'status-on-btn' : 'status-off-btn'"
                                    :disabled="togglingGoodsIds.has(item.id)"
                                >
                                    <svg v-if="togglingGoodsIds.has(item.id)" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" class="loading-spin">
                                        <line x1="12" y1="2" x2="12" y2="6"></line>
                                        <line x1="12" y1="18" x2="12" y2="22"></line>
                                        <line x1="4.93" y1="4.93" x2="7.76" y2="7.76"></line>
                                        <line x1="16.24" y1="16.24" x2="19.07" y2="19.07"></line>
                                        <line x1="2" y1="12" x2="6" y2="12"></line>
                                        <line x1="18" y1="12" x2="22" y2="12"></line>
                                        <line x1="4.93" y1="19.07" x2="7.76" y2="16.24"></line>
                                        <line x1="16.24" y1="7.76" x2="19.07" y2="4.93"></line>
                                    </svg>
                                    <svg v-else-if="item.status === 1" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3">
                                        <polyline points="20 6 9 17 4 12"/>
                                    </svg>
                                    <svg v-else width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3">
                                        <line x1="12" y1="5" x2="12" y2="19"/>
                                        <line x1="5" y1="12" x2="19" y2="12"/>
                                    </svg>
                                </button>
                                <button class="action-btn delete-btn" @click="handleDelete(item)" v-if="canWrite" title="删除">
                                    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                                        <polyline points="3 6 5 6 21 6"/>
                                        <path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"/>
                                        <line x1="10" y1="11" x2="10" y2="17"/>
                                        <line x1="14" y1="11" x2="14" y2="17"/>
                                    </svg>
                                </button>
                            </td>
                        </tr>
                    </tbody>
                    <tbody v-else>
                        <tr>
                            <td colspan="10" class="empty-data">
                                <div class="empty-wrapper">
                                    <div class="empty-icon">
                                        <svg width="64" height="64" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">
                                            <path d="M6 2L3 6v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2V6l-3-4z"/>
                                            <line x1="3" y1="6" x2="21" y2="6"/>
                                            <path d="M16 10a4 4 0 0 1-8 0"/>
                                        </svg>
                                    </div>
                                    <p class="empty-text">暂无商品数据</p>
                                    <button v-if="canWrite" class="empty-add-btn" @click="handleAddGoods">
                                        添加第一个商品
                                    </button>
                                </div>
                            </td>
                        </tr>
                    </tbody>
                </table>
            </div>

            <div class="pagination" v-if="total > 0">
                <div class="pagination-left">
                    <div class="batch-actions" v-if="selectedIds.length > 0 && canWrite">
                        <span class="selected-info">已选择 {{ selectedIds.length }} 项</span>
                        <button class="batch-btn" @click="handleBatchOn">批量上架</button>
                        <button class="batch-btn" @click="handleBatchOff">批量下架</button>
                        <button class="batch-btn danger" @click="handleBatchDelete">批量删除</button>
                    </div>
                    <div class="pagination-info">
                        共 {{ total }} 条记录，第 {{ currentPage }} / {{ totalPages }} 页
                    </div>
                </div>
                <div class="pagination-right">
                    <div class="page-size-selector">
                        <span>每页</span>
                        <select v-model="pageSize" @change="handlePageSizeChange" class="page-size-select">
                            <option :value="10">10</option>
                            <option :value="20">20</option>
                            <option :value="50">50</option>
                            <option :value="100">100</option>
                        </select>
                        <span>条</span>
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
        </div>

        <Toast 
            :visible="toastState.visible" @update:visible="val => toastState.visible = val"
            :type="toastState.type"
            :title="toastState.title"
            :message="toastState.message"
            :duration="toastState.duration"
        />

        <ConfirmDialog 
:visible="confirmState.visible" @update:visible="val => confirmState.visible = val"
            :title="confirmState.title"
            :message="confirmState.message"
            :confirm-text="confirmState.confirmText"
            :icon-type="confirmState.iconType"
            :loading="confirmState.loading"
            @confirm="handleConfirmAction"
        />

        <!-- 图片预览遮罩层 -->
        <div class="image-preview-overlay" v-if="imagePreviewState.visible" @click="closeImagePreview">
            <div class="image-preview-container" @click.stop>
                <button class="preview-close-btn" @click="closeImagePreview">
                    <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                        <line x1="18" y1="6" x2="6" y2="18"/>
                        <line x1="6" y1="6" x2="18" y2="18"/>
                    </svg>
                </button>
                <div class="preview-image-wrapper">
                    <img :src="imagePreviewState.url || defaultImage" :alt="imagePreviewState.name" class="preview-image">
                </div>
                <div class="preview-info" v-if="imagePreviewState.name">
                    <span class="preview-name">{{ imagePreviewState.name }}</span>
                </div>
            </div>
        </div>

        <div class="add-goods-dialog" v-if="addDialogVisible" @click.self="addDialogVisible = false">
            <div class="add-goods-modal">
                <div class="modal-header">
                    <h3>添加商品</h3>
                    <button class="close-btn" @click="addDialogVisible = false">&times;</button>
                </div>
                <div class="modal-body">
                    <div class="form-group">
                        <label class="form-label"><span class="required">*</span> 商品名称</label>
                        <input 
                            type="text" 
                            v-model="addForm.name" 
                            placeholder="请输入商品名称"
                            class="form-input"
                        >
                    </div>
                    <div class="form-group">
                        <label class="form-label"><span class="required">*</span> 商品分类</label>
                        <Cascader 
                            v-model="addForm.cid_three" 
                            placeholder="请选择商品分类"
                        />
                    </div>
                    <div class="form-row">
                        <div class="form-group">
                            <label class="form-label"><span class="required">*</span> 商品价格</label>
                            <input 
                                type="number" 
                                v-model="addForm.price" 
                                placeholder="请输入价格"
                                class="form-input"
                                min="0"
                                step="0.01"
                            >
                        </div>
                        <div class="form-group">
                            <label class="form-label"><span class="required">*</span> 商品库存</label>
                            <input 
                                type="number" 
                                v-model="addForm.stock" 
                                placeholder="请输入库存"
                                class="form-input"
                                min="0"
                            >
                        </div>
                    </div>
                    <div class="form-group">
                        <label class="form-label"><span class="required">*</span> 商品状态</label>
                        <div class="status-radio">
                            <label class="radio-item">
                                <input type="radio" v-model="addForm.state" :value="1">
                                <span class="radio-text">上架</span>
                            </label>
                            <label class="radio-item">
                                <input type="radio" v-model="addForm.state" :value="0">
                                <span class="radio-text">下架</span>
                            </label>
                        </div>
                    </div>
                    <div class="form-group">
                        <label class="form-label"><span class="required">*</span> 权重</label>
                        <input 
                            type="number" 
                            v-model="addForm.hot" 
                            placeholder="数值越小越靠前"
                            class="form-input"
                            min="0"
                        >
                        <span class="form-hint">用于商品排序，数值越小越靠前显示</span>
                    </div>
                    <div class="form-group">
                        <label class="form-label"><span class="required">*</span> 是否促销</label>
                        <div class="status-radio">
                            <label class="radio-item">
                                <input type="radio" v-model="addForm.is_promote" :value="1">
                                <span class="radio-text">是</span>
                            </label>
                            <label class="radio-item">
                                <input type="radio" v-model="addForm.is_promote" :value="0">
                                <span class="radio-text">否</span>
                            </label>
                        </div>
                    </div>
                    <div class="form-group" v-if="addForm.is_promote === 1">
                        <label class="form-label"><span class="required">*</span> 促销价格</label>
                        <input 
                            type="number" 
                            v-model="addForm.promote_price" 
                            placeholder="请输入促销价格"
                            class="form-input"
                            min="0"
                            step="0.01"
                        >
                    </div>
                    <div class="form-group" v-if="addForm.is_promote === 1">
                        <label class="form-label"><span class="required">*</span> 促销剩余数量</label>
                        <input 
                            type="number" 
                            v-model="addForm.hot_number" 
                            placeholder="请输入促销剩余数量"
                            class="form-input"
                            min="0"
                        >
                    </div>
                    <div class="form-row" v-if="addForm.is_promote === 1">
                        <div class="form-group">
                            <label class="form-label"><span class="required">*</span> 促销开始时间</label>
                            <input 
                                type="datetime-local" 
                                v-model="addForm.promote_start_time" 
                                class="form-input"
                            >
                        </div>
                        <div class="form-group">
                            <label class="form-label"><span class="required">*</span> 促销结束时间</label>
                            <input 
                                type="datetime-local" 
                                v-model="addForm.promote_end_time" 
                                class="form-input"
                            >
                        </div>
                    </div>
                    <div class="form-group">
                        <label class="form-label">商品详情</label>
                        <EditorComponent 
                            v-model="addForm.description" 
                            placeholder="请输入商品详情（选填）"
                            :height="300"
                        />
                    </div>
                    <div class="form-group">
                        <label class="form-label">大照片</label>
                        <div class="image-upload-list">
                            <div class="image-upload-item" v-for="(img, index) in addForm.bigImages" :key="'big-' + index">
                                <div class="image-preview-wrapper" v-if="img.preview || img.url">
                                    <img :src="img.preview || img.url" class="image-preview" @click="openImagePreview(img.preview || img.url, '大照片')">
                                    <button type="button" class="remove-image-btn" @click.stop="removeImage('big', index)">
                                        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                                            <line x1="18" y1="6" x2="6" y2="18"></line>
                                            <line x1="6" y1="6" x2="18" y2="18"></line>
                                        </svg>
                                    </button>
                                    <div class="preview-icon-overlay">
                                        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                                            <circle cx="11" cy="11" r="8"/>
                                            <path d="M21 21l-4.35-4.35"/>
                                            <line x1="11" y1="8" x2="11" y2="14"/>
                                            <line x1="8" y1="11" x2="14" y2="11"/>
                                        </svg>
                                    </div>
                                </div>
                                <div class="upload-area" v-else>
                                    <input 
                                        type="file" 
                                        :id="'big-image-' + index" 
                                        accept="image/jpeg,image/png,image/gif,image/webp"
                                        @change="(e) => handleImageSelect(e, 'big', index, 'add')"
                                        class="file-input"
                                    >
                                    <label :for="'big-image-' + index" class="upload-label">
                                        <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                                            <rect x="3" y="3" width="18" height="18" rx="2" ry="2"/>
                                            <circle cx="8.5" cy="8.5" r="1.5"/>
                                            <polyline points="21 15 16 10 5 21"/>
                                        </svg>
                                        <span>点击上传大照片</span>
                                    </label>
                                </div>
                            </div>
                            <button type="button" class="add-image-btn" @click="addImage('big')" v-if="addForm.bigImages.length < 5">
                                <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                                    <line x1="12" y1="5" x2="12" y2="19"></line>
                                    <line x1="5" y1="12" x2="19" y2="12"></line>
                                </svg>
                                <span>添加大照片</span>
                            </button>
                        </div>
                    </div>
                    <div class="form-group">
                        <label class="form-label">小照片</label>
                        <div class="image-upload-list">
                            <div class="image-upload-item" v-for="(img, index) in addForm.smallImages" :key="'small-' + index">
                                <div class="image-preview-wrapper" v-if="img.preview || img.url">
                                    <img :src="img.preview || img.url" class="image-preview" @click="openImagePreview(img.preview || img.url, '小照片')">
                                    <button type="button" class="remove-image-btn" @click.stop="removeImage('small', index)">
                                        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                                            <line x1="18" y1="6" x2="6" y2="18"></line>
                                            <line x1="6" y1="6" x2="18" y2="18"></line>
                                        </svg>
                                    </button>
                                    <div class="preview-icon-overlay">
                                        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                                            <circle cx="11" cy="11" r="8"/>
                                            <path d="M21 21l-4.35-4.35"/>
                                            <line x1="11" y1="8" x2="11" y2="14"/>
                                            <line x1="8" y1="11" x2="14" y2="11"/>
                                        </svg>
                                    </div>
                                </div>
                                <div class="upload-area" v-else>
                                    <input 
                                        type="file" 
                                        :id="'small-image-' + index" 
                                        accept="image/jpeg,image/png,image/gif,image/webp"
                                        @change="(e) => handleImageSelect(e, 'small', index, 'add')"
                                        class="file-input"
                                    >
                                    <label :for="'small-image-' + index" class="upload-label">
                                        <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                                            <rect x="3" y="3" width="18" height="18" rx="2" ry="2"/>
                                            <circle cx="8.5" cy="8.5" r="1.5"/>
                                            <polyline points="21 15 16 10 5 21"/>
                                        </svg>
                                        <span>点击上传小照片</span>
                                    </label>
                                </div>
                            </div>
                            <button type="button" class="add-image-btn" @click="addImage('small')" v-if="addForm.smallImages.length < 5">
                                <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                                    <line x1="12" y1="5" x2="12" y2="19"></line>
                                    <line x1="5" y1="12" x2="19" y2="12"></line>
                                </svg>
                                <span>添加小照片</span>
                            </button>
                        </div>
                    </div>
                    <div class="form-group">
                        <div class="attributes-section-header">
                            <label class="form-label">商品属性</label>
                            <div class="attribute-actions">
                                <button type="button" class="view-category-attributes-btn" @click="showCategoryAttributes" v-if="addForm.cid_three">
                                    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                                        <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/>
                                        <polyline points="14 2 14 8 20 8"/>
                                        <line x1="16" y1="13" x2="8" y2="13"/>
                                        <line x1="16" y1="17" x2="8" y2="17"/>
                                        <polyline points="10 9 9 9 8 9"/>
                                    </svg>
                                    <span>查看分类属性</span>
                                </button>
                                <button type="button" class="add-attribute-btn" @click="addAttribute">
                                    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                                        <line x1="12" y1="5" x2="12" y2="19"></line>
                                        <line x1="5" y1="12" x2="19" y2="12"></line>
                                    </svg>
                                    <span>添加属性</span>
                                </button>
                            </div>
                        </div>
                        <div class="attributes-list-container">
                            <div class="attribute-edit-item" v-for="(attr, index) in addForm.attributes" :key="'add-attr-' + index">
                                <div class="attribute-edit-row">
                                    <div class="attribute-edit-field">
                                        <label class="attribute-field-label">属性名</label>
                                        <input 
                                            type="text" 
                                            v-model="attr.name" 
                                            placeholder="如：颜色、尺寸"
                                            class="form-input attribute-input"
                                        >
                                    </div>
                                    <div class="attribute-edit-field">
                                        <label class="attribute-field-label">属性值</label>
                                        <input 
                                            type="text" 
                                            v-model="attr.value" 
                                            placeholder="如：红色、XL"
                                            class="form-input attribute-input"
                                        >
                                    </div>
                                    <div class="attribute-edit-field">
                                        <label class="attribute-field-label">属性类型</label>
                                        <select v-model="attr._type" class="form-select attribute-select">
                                            <option value="static">静态</option>
                                            <option value="dynamic">动态</option>
                                        </select>
                                    </div>
                                    <button type="button" class="remove-attribute-btn" @click="removeAttribute(index)" v-if="addForm.attributes.length > 0">
                                        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                                            <polyline points="3 6 5 6 21 6"></polyline>
                                            <path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"></path>
                                            <line x1="10" y1="11" x2="10" y2="17"></line>
                                            <line x1="14" y1="11" x2="14" y2="17"></line>
                                        </svg>
                                    </button>
                                </div>
                            </div>
                            <div class="empty-attributes-tip" v-if="!addForm.attributes || addForm.attributes.length === 0">
                                <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">
                                    <path d="M6 2L3 6v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2V6l-3-4z"></path>
                                    <line x1="3" y1="6" x2="21" y2="6"></line>
                                    <path d="M16 10a4 4 0 0 1-8 0"></path>
                                </svg>
                                <span>暂无商品属性，点击右上角"添加属性"按钮添加</span>
                            </div>
                        </div>
                    </div>
                </div>
                <div class="modal-footer">
                    <button class="cancel-btn" @click="addDialogVisible = false">取消</button>
                    <button class="submit-btn" @click="submitAddGoods" :disabled="addFormLoading">
                        {{ addFormLoading ? '提交中...' : '确认添加' }}
                    </button>
                </div>
            </div>
        </div>

        <div class="view-attributes-dialog" v-if="viewCategoryAttributesDialogVisible" @click.self="viewCategoryAttributesDialogVisible = false">
            <div class="view-attributes-modal">
                <div class="modal-header">
                    <h3>分类预设属性</h3>
                    <button class="close-btn" @click="viewCategoryAttributesDialogVisible = false">&times;</button>
                </div>
                <div class="modal-body">
                    <div class="loading-wrapper" v-if="categoryAttributesLoading">
                        <div class="loading-spinner">
                            <div class="spinner"></div>
                            <span>加载中...</span>
                        </div>
                    </div>
                    <div class="attributes-preview-list" v-else>
                        <div class="attribute-preview-item" v-for="(attr, index) in categoryAttributes" :key="'preview-' + index">
                            <div class="preview-header">
                                <span class="preview-index">{{ index + 1 }}</span>
                                <span class="preview-name">{{ attr.name || '未命名属性' }}</span>
                                <span class="preview-type" :class="'type-' + attr._type">
                                    {{ getTypeName(attr._type) }}
                                </span>
                            </div>
                            <div class="preview-value">
                                <span class="value-label">属性值:</span>
                                <span class="value-content">{{ attr.value || '-' }}</span>
                            </div>
                            <div class="preview-actions">
                                <button type="button" class="use-attribute-btn" @click="useAttribute(attr)">
                                    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                                        <polyline points="20 6 9 17 4 12"/>
                                    </svg>
                                    <span>使用此属性</span>
                                </button>
                            </div>
                        </div>
                        <div class="empty-preview-tip" v-if="!categoryAttributes || categoryAttributes.length === 0">
                            <svg width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">
                                <path d="M6 2L3 6v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2V6l-3-4z"/>
                                <line x1="3" y1="6" x2="21" y2="6"/>
                                <path d="M16 10a4 4 0 0 1-8 0"/>
                            </svg>
                            <p>该分类下暂无预设属性</p>
                        </div>
                    </div>
                </div>
                <div class="modal-footer">
                    <button class="cancel-btn" @click="viewCategoryAttributesDialogVisible = false">关闭</button>
                </div>
            </div>
        </div>

        <div class="edit-goods-dialog" v-if="editDialogVisible" @click.self="editDialogVisible = false">
            <div class="edit-goods-modal">
                <div class="modal-header">
                    <h3>编辑商品</h3>
                    <button class="close-btn" @click="editDialogVisible = false">&times;</button>
                </div>
                <div class="modal-body">
                    <div class="form-group">
                        <label class="form-label"><span class="required">*</span> 商品名称</label>
                        <input 
                            type="text" 
                            v-model="editForm.name" 
                            placeholder="请输入商品名称"
                            class="form-input"
                        >
                    </div>
                    <div class="form-group">
                        <label class="form-label"><span class="required">*</span> 商品分类</label>
                        <Cascader 
                            v-model="editForm.cid_three" 
                            placeholder="请选择商品分类"
                        />
                    </div>
                    <div class="form-row">
                        <div class="form-group">
                            <label class="form-label"><span class="required">*</span> 商品价格</label>
                            <input 
                                type="number" 
                                v-model="editForm.price" 
                                placeholder="请输入价格"
                                class="form-input"
                                min="0"
                                step="0.01"
                            >
                        </div>
                        <div class="form-group">
                            <label class="form-label"><span class="required">*</span> 商品库存</label>
                            <input 
                                type="number" 
                                v-model="editForm.number" 
                                placeholder="请输入库存"
                                class="form-input"
                                min="0"
                            >
                        </div>
                    </div>
                    <div class="form-group">
                        <label class="form-label"><span class="required">*</span> 商品状态</label>
                        <div class="status-radio">
                            <label class="radio-item">
                                <input type="radio" v-model="editForm.state" :value="1">
                                <span class="radio-text">上架</span>
                            </label>
                            <label class="radio-item">
                                <input type="radio" v-model="editForm.state" :value="0">
                                <span class="radio-text">下架</span>
                            </label>
                        </div>
                    </div>
                    <div class="form-group">
                        <label class="form-label"><span class="required">*</span> 权重</label>
                        <input 
                            type="number" 
                            v-model="editForm.hot" 
                            placeholder="数值越小越靠前"
                            class="form-input"
                            min="0"
                        >
                        <span class="form-hint">用于商品排序，数值越小越靠前显示</span>
                    </div>
                    <div class="form-group">
                        <label class="form-label"><span class="required">*</span> 是否促销</label>
                        <div class="status-radio">
                            <label class="radio-item">
                                <input type="radio" v-model="editForm.is_promote" :value="1">
                                <span class="radio-text">是</span>
                            </label>
                            <label class="radio-item">
                                <input type="radio" v-model="editForm.is_promote" :value="0">
                                <span class="radio-text">否</span>
                            </label>
                        </div>
                    </div>
                    <div class="form-group" v-if="editForm.is_promote === 1">
                        <label class="form-label"><span class="required">*</span> 促销价格</label>
                        <input 
                            type="number" 
                            v-model="editForm.promote_price" 
                            placeholder="请输入促销价格"
                            class="form-input"
                            min="0"
                            step="0.01"
                        >
                    </div>
                    <div class="form-group" v-if="editForm.is_promote === 1">
                        <label class="form-label"><span class="required">*</span> 促销剩余数量</label>
                        <input 
                            type="number" 
                            v-model="editForm.hot_number" 
                            placeholder="请输入促销剩余数量"
                            class="form-input"
                            min="0"
                        >
                    </div>
                    <div class="form-row" v-if="editForm.is_promote === 1">
                        <div class="form-group">
                            <label class="form-label"><span class="required">*</span> 促销开始时间</label>
                            <input 
                                type="datetime-local" 
                                v-model="editForm.promote_start_time" 
                                class="form-input"
                            >
                        </div>
                        <div class="form-group">
                            <label class="form-label"><span class="required">*</span> 促销结束时间</label>
                            <input 
                                type="datetime-local" 
                                v-model="editForm.promote_end_time" 
                                class="form-input"
                            >
                        </div>
                    </div>
                    <div class="form-group">
                        <label class="form-label">商品详情</label>
                        <EditorComponent 
                            v-model="editForm.description" 
                            placeholder="请输入商品详情（选填）"
                            :height="300"
                        />
                    </div>
                    <div class="form-group">
                        <label class="form-label">大照片</label>
                        <div class="image-upload-list">
                            <div class="image-upload-item" v-for="(img, index) in editForm.bigImages" :key="'edit-big-' + index">
                                <div class="image-preview-wrapper" v-if="img.preview || img.url">
                                    <img :src="img.preview || img.url" class="image-preview" @click="openImagePreview(img.preview || img.url, '大照片')">
                                    <button type="button" class="remove-image-btn" @click.stop="removeEditImage('big', index)">
                                        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                                            <line x1="18" y1="6" x2="6" y2="18"></line>
                                            <line x1="6" y1="6" x2="18" y2="18"></line>
                                        </svg>
                                    </button>
                                    <div class="preview-icon-overlay">
                                        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                                            <circle cx="11" cy="11" r="8"/>
                                            <path d="M21 21l-4.35-4.35"/>
                                            <line x1="11" y1="8" x2="11" y2="14"/>
                                            <line x1="8" y1="11" x2="14" y2="11"/>
                                        </svg>
                                    </div>
                                </div>
                                <div class="upload-area" v-else>
                                    <input 
                                        type="file" 
                                        :id="'edit-big-image-' + index" 
                                        accept="image/jpeg,image/png,image/gif,image/webp"
                                        @change="(e) => handleImageSelect(e, 'big', index, 'edit')"
                                        class="file-input"
                                    >
                                    <label :for="'edit-big-image-' + index" class="upload-label">
                                        <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                                            <rect x="3" y="3" width="18" height="18" rx="2" ry="2"/>
                                            <circle cx="8.5" cy="8.5" r="1.5"/>
                                            <polyline points="21 15 16 10 5 21"/>
                                        </svg>
                                        <span>点击上传大照片</span>
                                    </label>
                                </div>
                            </div>
                            <button type="button" class="add-image-btn" @click="addEditImage('big')" v-if="editForm.bigImages.length < 5">
                                <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                                    <line x1="12" y1="5" x2="12" y2="19"></line>
                                    <line x1="5" y1="12" x2="19" y2="12"></line>
                                </svg>
                                <span>添加大照片</span>
                            </button>
                        </div>
                    </div>
                    <div class="form-group">
                        <label class="form-label">小照片</label>
                        <div class="image-upload-list">
                            <div class="image-upload-item" v-for="(img, index) in editForm.smallImages" :key="'edit-small-' + index">
                                <div class="image-preview-wrapper" v-if="img.preview || img.url">
                                    <img :src="img.preview || img.url" class="image-preview" @click="openImagePreview(img.preview || img.url, '小照片')">
                                    <button type="button" class="remove-image-btn" @click.stop="removeEditImage('small', index)">
                                        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                                            <line x1="18" y1="6" x2="6" y2="18"></line>
                                            <line x1="6" y1="6" x2="18" y2="18"></line>
                                        </svg>
                                    </button>
                                    <div class="preview-icon-overlay">
                                        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                                            <circle cx="11" cy="11" r="8"/>
                                            <path d="M21 21l-4.35-4.35"/>
                                            <line x1="11" y1="8" x2="11" y2="14"/>
                                            <line x1="8" y1="11" x2="14" y2="11"/>
                                        </svg>
                                    </div>
                                </div>
                                <div class="upload-area" v-else>
                                    <input 
                                        type="file" 
                                        :id="'edit-small-image-' + index" 
                                        accept="image/jpeg,image/png,image/gif,image/webp"
                                        @change="(e) => handleImageSelect(e, 'small', index, 'edit')"
                                        class="file-input"
                                    >
                                    <label :for="'edit-small-image-' + index" class="upload-label">
                                        <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                                            <rect x="3" y="3" width="18" height="18" rx="2" ry="2"/>
                                            <circle cx="8.5" cy="8.5" r="1.5"/>
                                            <polyline points="21 15 16 10 5 21"/>
                                        </svg>
                                        <span>点击上传小照片</span>
                                    </label>
                                </div>
                            </div>
                            <button type="button" class="add-image-btn" @click="addEditImage('small')" v-if="editForm.smallImages.length < 5">
                                <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                                    <line x1="12" y1="5" x2="12" y2="19"></line>
                                    <line x1="5" y1="12" x2="19" y2="12"></line>
                                </svg>
                                <span>添加小照片</span>
                            </button>
                        </div>
                    </div>
                    <div class="form-group">
                        <label class="form-label">详情照片</label>
                        <div class="image-upload-list">
                            <div class="image-upload-item" v-for="(img, index) in editForm.detailImages" :key="'edit-detail-' + index">
                                <div class="image-preview-wrapper" v-if="img.preview || img.url">
                                    <img :src="img.preview || img.url" class="image-preview" @click="openImagePreview(img.preview || img.url, '详情照片')">
                                    <button type="button" class="remove-image-btn" @click.stop="removeEditDetailImage(index)">
                                        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                                            <line x1="18" y1="6" x2="6" y2="18"></line>
                                            <line x1="6" y1="6" x2="18" y2="18"></line>
                                        </svg>
                                    </button>
                                    <div class="preview-icon-overlay">
                                        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                                            <circle cx="11" cy="11" r="8"/>
                                            <path d="M21 21l-4.35-4.35"/>
                                            <line x1="11" y1="8" x2="11" y2="14"/>
                                            <line x1="8" y1="11" x2="14" y2="11"/>
                                        </svg>
                                    </div>
                                </div>
                                <div class="upload-area" v-else>
                                    <input 
                                        type="file" 
                                        :id="'edit-detail-image-' + index" 
                                        accept="image/jpeg,image/png,image/gif,image/webp"
                                        @change="(e) => handleDetailImageSelect(e, index)"
                                        class="file-input"
                                    >
                                    <label :for="'edit-detail-image-' + index" class="upload-label">
                                        <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                                            <rect x="3" y="3" width="18" height="18" rx="2" ry="2"/>
                                            <circle cx="8.5" cy="8.5" r="1.5"/>
                                            <polyline points="21 15 16 10 5 21"/>
                                        </svg>
                                        <span>点击上传详情照片</span>
                                    </label>
                                </div>
                            </div>
                            <button type="button" class="add-image-btn" @click="addEditDetailImage">
                                <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                                    <line x1="12" y1="5" x2="12" y2="19"></line>
                                    <line x1="5" y1="12" x2="19" y2="12"></line>
                                </svg>
                                <span>添加详情照片</span>
                            </button>
                        </div>
                    </div>
                    <div class="form-group">
                        <div class="attributes-section-header">
                            <label class="form-label">商品属性关联</label>
                            <div class="attribute-actions">
                                <button type="button" class="view-category-attributes-btn" @click="loadEditCategoryAttributes" v-if="editForm.cid_three" :disabled="editAttributesLoading">
                                    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                                        <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/>
                                        <polyline points="14 2 14 8 20 8"/>
                                        <line x1="16" y1="13" x2="8" y2="13"/>
                                        <line x1="16" y1="17" x2="8" y2="17"/>
                                        <polyline points="10 9 9 9 8 9"/>
                                    </svg>
                                    <span>{{ editAttributesLoading ? '加载中...' : '加载分类属性' }}</span>
                                </button>
                            </div>
                        </div>
                        <div class="attributes-list-container">
                            <div class="loading-wrapper" v-if="editAttributesLoading">
                                <div class="loading-spinner">
                                    <div class="spinner"></div>
                                    <span>加载属性中...</span>
                                </div>
                            </div>
                            <div v-else-if="editForm.categoryAttributes && editForm.categoryAttributes.length > 0">
                                <div class="attribute-link-item" v-for="(attr, index) in editForm.categoryAttributes" :key="'edit-cat-attr-' + index">
                                    <div class="attribute-link-row">
                                        <label class="attribute-checkbox">
                                            <input 
                                                type="checkbox" 
                                                v-model="attr.is_linked"
                                                @change="handleAttributeLinkChange(attr)"
                                            >
                                            <span class="checkbox-custom"></span>
                                        </label>
                                        <div class="attribute-link-info">
                                            <span class="attribute-link-name">{{ attr.name }}</span>
                                            <span class="attribute-link-type" :class="'type-' + attr._type">
                                                {{ attr._type === 'static' ? '静态' : '动态' }}
                                            </span>
                                        </div>
                                        <div class="attribute-link-value" v-if="attr.is_linked">
                                            <input 
                                                type="text" 
                                                v-model="attr.custom_value" 
                                                :placeholder="'默认值: ' + (attr.value || '-')"
                                                class="form-input attribute-value-input"
                                            >
                                        </div>
                                    </div>
                                </div>
                            </div>
                            <div class="empty-attributes-tip" v-else>
                                <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">
                                    <path d="M6 2L3 6v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2V6l-3-4z"></path>
                                    <line x1="3" y1="6" x2="21" y2="6"></line>
                                    <path d="M16 10a4 4 0 0 1-8 0"></path>
                                </svg>
                                <span>请先选择商品分类，然后点击"加载分类属性"按钮</span>
                            </div>
                        </div>
                    </div>
                </div>
                <div class="modal-footer">
                    <button class="cancel-btn" @click="editDialogVisible = false">取消</button>
                    <button class="submit-btn" @click="submitEditGoods" :disabled="editFormLoading">
                        {{ editFormLoading ? '提交中...' : '确认更新' }}
                    </button>
                </div>
            </div>
        </div>

        <div class="detail-goods-dialog" v-if="detailDialogVisible" @click.self="detailDialogVisible = false">
            <div class="detail-goods-modal">
                <div class="modal-header">
                    <h3>商品详情</h3>
                    <button class="close-btn" @click="detailDialogVisible = false">&times;</button>
                </div>
                <div class="modal-body">
                    <div class="loading-overlay" v-if="detailLoading">
                        <div class="loading-spinner">
                            <div class="spinner"></div>
                            <span>加载中...</span>
                        </div>
                    </div>
                    <div class="detail-content" v-else>
                        <div class="detail-section">
                            <div class="detail-row">
                                <div class="detail-label">商品ID</div>
                                <div class="detail-value">{{ detailData.id }}</div>
                            </div>
                            <div class="detail-row">
                                <div class="detail-label">商品名称</div>
                                <div class="detail-value">{{ detailData.name }}</div>
                            </div>
                            <div class="detail-row">
                                <div class="detail-label">商品分类</div>
                                <div class="detail-value">{{ detailData.categoryName }}</div>
                            </div>
                            <div class="detail-row">
                                <div class="detail-label">商品价格</div>
                                <div class="detail-value price">
                                    <span class="price-symbol">¥</span>
                                    <span class="price-value">{{ formatPrice(detailData.price) }}</span>
                                </div>
                            </div>
                            <div class="detail-row">
                                <div class="detail-label">商品库存</div>
                                <div class="detail-value" :class="getStockClass(detailData.number)">
                                    {{ detailData.number }}
                                </div>
                            </div>
                            <div class="detail-row">
                                <div class="detail-label">商品状态</div>
                                <div class="detail-value">
                                    <span class="status-tag" :class="detailData.state === 1 ? 'status-on' : 'status-off'">
                                        {{ detailData.state === 1 ? '上架' : '下架' }}
                                    </span>
                                </div>
                            </div>
                            <div class="detail-row">
                                <div class="detail-label">权重</div>
                                <div class="detail-value">{{ detailData.hot !== undefined && detailData.hot !== null ? detailData.hot : '-' }}</div>
                            </div>
                        </div>
                        <div class="detail-section promote-section" v-if="detailData.is_promote === 1">
                            <div class="section-title promote-title">
                                <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                                    <path d="M20.59 13.41l-7.17 7.17a2 2 0 0 1-2.83 0L2 12V2h10l8.59 8.59a2 2 0 0 1 0 2.82z"/>
                                    <line x1="7" y1="7" x2="7.01" y2="7"/>
                                </svg>
                                促销信息
                            </div>
                            <div class="detail-row">
                                <div class="detail-label">促销价格</div>
                                <div class="detail-value price promote-price">
                                    <span class="price-symbol">¥</span>
                                    <span class="price-value">{{ formatPrice(detailData.promote_price) }}</span>
                                </div>
                            </div>
                            <div class="detail-row">
                                <div class="detail-label">促销时间</div>
                                <div class="detail-value promote-time">
                                    <span class="time-range">{{ detailData.promote_start_time || '-' }}</span>
                                    <span class="time-separator">至</span>
                                    <span class="time-range">{{ detailData.promote_end_time || '-' }}</span>
                                </div>
                            </div>
                            <div class="detail-row" v-if="detailData.hot_number !== null && detailData.hot_number !== undefined">
                                <div class="detail-label">促销剩余数量</div>
                                <div class="detail-value">{{ detailData.hot_number }}</div>
                            </div>
                        </div>
                        <div class="detail-section" v-if="detailData.introduction">
                            <div class="section-title">商品详情</div>
                            <div class="detail-description rich-content" v-html="detailData.introduction"></div>
                        </div>
                        <div class="detail-section" v-if="detailData.attributes && detailData.attributes.length > 0">
                            <div class="section-title">商品属性</div>
                            <div class="attributes-list">
                                <div class="attribute-item" v-for="attr in detailData.attributes" :key="attr.id">
                                    <span class="attribute-name">{{ attr.name }}</span>
                                    <span class="attribute-value">{{ attr.value || '-' }}</span>
                                    <span class="attribute-type" :class="'type-' + attr._type">
                                        {{ attr._type === 'static' ? '静态' : '动态' }}
                                    </span>
                                </div>
                            </div>
                        </div>
                        <div class="detail-section" v-if="detailData.big_img">
                            <div class="section-title">大照片</div>
                            <div class="detail-images">
                                <div 
                                    class="detail-image-item" 
                                    v-for="(img, index) in detailData.big_img.split(',').filter(i => i.trim())" 
                                    :key="'big-' + index"
                                    @click="openImagePreview(getFullImageUrl(img), '大照片')"
                                >
                                    <img :src="getFullImageUrl(img)" :alt="'大照片' + (index + 1)" @error="handleImageError">
                                    <div class="detail-image-overlay">
                                        <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                                            <circle cx="11" cy="11" r="8"/>
                                            <path d="M21 21l-4.35-4.35"/>
                                            <line x1="11" y1="8" x2="11" y2="14"/>
                                            <line x1="8" y1="11" x2="14" y2="11"/>
                                        </svg>
                                    </div>
                                </div>
                            </div>
                        </div>
                        <div class="detail-section" v-if="detailData.small_img">
                            <div class="section-title">小照片</div>
                            <div class="detail-images">
                                <div 
                                    class="detail-image-item" 
                                    v-for="(img, index) in detailData.small_img.split(',').filter(i => i.trim())" 
                                    :key="'small-' + index"
                                    @click="openImagePreview(getFullImageUrl(img), '小照片')"
                                >
                                    <img :src="getFullImageUrl(img)" :alt="'小照片' + (index + 1)" @error="handleImageError">
                                    <div class="detail-image-overlay">
                                        <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                                            <circle cx="11" cy="11" r="8"/>
                                            <path d="M21 21l-4.35-4.35"/>
                                            <line x1="11" y1="8" x2="11" y2="14"/>
                                            <line x1="8" y1="11" x2="14" y2="11"/>
                                        </svg>
                                    </div>
                                </div>
                            </div>
                        </div>
                        <div class="detail-section" v-if="detailData.detail_images && detailData.detail_images.length > 0">
                            <div class="section-title">详情照片</div>
                            <div class="detail-images">
                                <div 
                                    class="detail-image-item" 
                                    v-for="(img, index) in detailData.detail_images" 
                                    :key="'detail-' + index"
                                    @click="openImagePreview(getFullImageUrl(img.image_url), '详情照片')"
                                >
                                    <img :src="getFullImageUrl(img.image_url)" :alt="'详情照片' + (index + 1)" @error="handleImageError">
                                    <div class="detail-image-overlay">
                                        <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                                            <circle cx="11" cy="11" r="8"/>
                                            <path d="M21 21l-4.35-4.35"/>
                                            <line x1="11" y1="8" x2="11" y2="14"/>
                                            <line x1="8" y1="11" x2="14" y2="11"/>
                                        </svg>
                                    </div>
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
                <div class="modal-footer">
                    <button class="cancel-btn" @click="detailDialogVisible = false">关闭</button>
                </div>
            </div>
        </div>
    </div>
</template>

<script setup>
/**
 * 商品列表页面
 * 功能：商品列表展示、筛选、搜索、分页、批量操作、状态切换、删除等
 */
import { ref, computed, onMounted, watch } from 'vue'
import { useStore } from 'vuex'
import Toast from '@/components/Toast.vue'
import ConfirmDialog from '@/components/ConfirmDialog.vue'
import Cascader from '@/components/Cascader.vue'
import EditorComponent from '@/components/EditorComponent.vue'
import { 
    getGoodsList, 
    toggleGoodsStatus, 
    deleteGoods, 
    batchGoodsOperation,
    addGoods,
    updateGoods,
    getGoodsDetail,
    getAttributeList,
    uploadGoodsImage,
    deleteGoodsImage,
    getGoodsAttributeList,
    linkGoodsAttribute,
    unlinkGoodsAttribute,
    batchLinkGoodsAttributes,
    getGoodsDetailImages,
    uploadGoodsDetailImage,
    deleteGoodsDetailImage,
    sortGoodsDetailImages
} from '@/api/index'
import base from '@/api/base'

/**
 * 获取完整的图片URL
 * @param {string} path - 图片相对路径（如 /static/images/goods/xxx.jpeg）
 * @returns {string} 完整的后端服务器图片URL
 */
const getFullImageUrl = (path) => {
    if (!path) return ''
    if (path.startsWith('http://') || path.startsWith('https://')) {
        return path
    }
    return base.baseURL + path
}

/**
 * 防抖函数
 * @param {Function} fn - 需要防抖的函数
 * @param {number} delay - 延迟时间（毫秒）
 * @returns {Function} 防抖后的函数
 */
const debounce = (fn, delay) => {
    let timer = null
    return function (...args) {
        if (timer) {
            clearTimeout(timer)
        }
        timer = setTimeout(() => {
            fn.apply(this, args)
        }, delay)
    }
}

const store = useStore()

const canWrite = computed(() => store.getters.canWrite)

/**
 * 打开图片预览
 * @param {string} url - 图片URL
 * @param {string} name - 商品名称
 */
const openImagePreview = (url, name) => {
    if (!url) {
        showToast('warning', '提示', '该商品暂无图片')
        return
    }
    imagePreviewState.value = {
        visible: true,
        url: url,
        name: name || ''
    }
}

/**
 * 关闭图片预览
 */
const closeImagePreview = () => {
    imagePreviewState.value = {
        visible: false,
        url: '',
        name: ''
    }
}

/**
 * 处理分类选择变化
 * @param {number} categoryId - 选中的分类 ID
 */
const handleCategoryChange = (categoryId) => {
    // 分类变化时自动触发搜索
    if (categoryId) {
        handleSearch()
    }
}

const loading = ref(false)
const goodsList = ref([])
const total = ref(0)
const currentPage = ref(1)
const pageSize = ref(5)
const selectedIds = ref([])
const selectAll = ref(false)
const togglingGoodsIds = ref(new Set()) // 正在切换状态的商品 ID 集合

const filterForm = ref({
    name: '',
    category: '',
    status: '',
    minPrice: null,
    maxPrice: null,
    isPromote: ''
})

const defaultImage = 'data:image/svg+xml,%3Csvg xmlns="http://www.w3.org/2000/svg" width="60" height="60" viewBox="0 0 24 24" fill="none" stroke="%23ccc" stroke-width="1"%3E%3Crect x="3" y="3" width="18" height="18" rx="2" ry="2"/%3E%3Ccircle cx="8.5" cy="8.5" r="1.5"/%3E%3Cpolyline points="21 15 16 10 5 21"/%3E%3C/svg%3E'

const totalPages = computed(() => Math.ceil(total.value / pageSize.value) || 1)

const toastState = ref({
    visible: false,
    type: 'success',
    title: '',
    message: '',
    duration: 3000
})

const confirmState = ref({
    visible: false,
    title: '确认操作',
    message: '',
    confirmText: '确定',
    iconType: 'danger',
    loading: false,
    callback: null
})

/**
 * 图片预览状态
 */
const imagePreviewState = ref({
    visible: false,
    url: '',
    name: ''
})

const addDialogVisible = ref(false)
const addFormLoading = ref(false)
const addForm = ref({
    name: '',
    cid_three: '',
    price: null,
    stock: null,
    state: 1,
    hot: 0,
    is_promote: 0,
    promote_price: null,
    promote_start_time: '',
    promote_end_time: '',
    hot_number: null,
    description: '',
    bigImages: [{ file: null, preview: null, url: null }],
    smallImages: [{ file: null, preview: null, url: null }],
    attributes: []
})

const viewCategoryAttributesDialogVisible = ref(false)
const categoryAttributesLoading = ref(false)
const categoryAttributes = ref([])

const editDialogVisible = ref(false)
const editFormLoading = ref(false)
const editAttributesLoading = ref(false)
const editForm = ref({
    id: null,
    name: '',
    cid_three: '',
    price: null,
    number: null,
    state: 1,
    hot: 0,
    is_promote: 0,
    promote_price: null,
    promote_start_time: '',
    promote_end_time: '',
    hot_number: null,
    description: '',
    bigImages: [{ file: null, preview: null, url: null }],
    smallImages: [{ file: null, preview: null, url: null }],
    detailImages: [{ file: null, preview: null, url: null, id: null }],
    attributes: [],
    categoryAttributes: []
})

const detailDialogVisible = ref(false)
const detailLoading = ref(false)
const detailData = ref({
    id: null,
    name: '',
    cid_three: null,
    categoryName: '',
    price: null,
    number: null,
    state: 1,
    hot: 0,
    introduction: '',
    big_img: '',
    small_img: '',
    attributes: [],
    detail_images: [],
    is_promote: 0,
    promote_price: null,
    promote_start_time: null,
    promote_end_time: null,
    hot_number: null
})

/**
 * 添加图片上传区域
 * @param {string} type - 图片类型：big/small
 */
const addImage = (type) => {
    if (type === 'big') {
        addForm.value.bigImages.push({ file: null, preview: null, url: null })
    } else {
        addForm.value.smallImages.push({ file: null, preview: null, url: null })
    }
}

/**
 * 移除图片
 * @param {string} type - 图片类型：big/small
 * @param {number} index - 索引
 */
const removeImage = (type, index) => {
    if (type === 'big') {
        addForm.value.bigImages.splice(index, 1)
        if (addForm.value.bigImages.length === 0) {
            addForm.value.bigImages.push({ file: null, preview: null, url: null })
        }
    } else {
        addForm.value.smallImages.splice(index, 1)
        if (addForm.value.smallImages.length === 0) {
            addForm.value.smallImages.push({ file: null, preview: null, url: null })
        }
    }
}

/**
 * 添加编辑弹窗的图片上传区域
 * @param {string} type - 图片类型：big/small
 */
const addEditImage = (type) => {
    if (type === 'big') {
        editForm.value.bigImages.push({ file: null, preview: null, url: null })
    } else {
        editForm.value.smallImages.push({ file: null, preview: null, url: null })
    }
}

/**
 * 移除编辑弹窗的图片
 * @param {string} type - 图片类型：big/small
 * @param {number} index - 索引
 */
const removeEditImage = async (type, index) => {
    const images = type === 'big' ? editForm.value.bigImages : editForm.value.smallImages
    const image = images[index]
    
    // 如果图片已存在于服务器（有url），需要调用后端API删除
    if (image.url && !image.file) {
        try {
            // 提取相对路径：从完整URL中提取 /static/images/goods/xxx.jpeg
            let imageUrl = image.url
            if (imageUrl.startsWith('http://') || imageUrl.startsWith('https://')) {
                // 从URL中提取路径部分
                const urlObj = new URL(imageUrl)
                imageUrl = urlObj.pathname
            }
            
            await deleteGoodsImage(editForm.value.id, {
                image_url: imageUrl,
                type: type
            })
            showToast('success', '删除成功', '图片已从服务器删除')
        } catch (error) {
            showToast('error', '删除失败', error.message || '无法删除图片')
            return
        }
    }
    
    // 从本地数组中移除
    images.splice(index, 1)
    if (images.length === 0) {
        images.push({ file: null, preview: null, url: null })
    }
}

/**
 * 添加编辑弹窗的详情照片上传区域
 */
const addEditDetailImage = () => {
    editForm.value.detailImages.push({ file: null, preview: null, url: null, id: null })
}

/**
 * 移除编辑弹窗的详情照片
 * @param {number} index - 索引
 */
const removeEditDetailImage = async (index) => {
    const image = editForm.value.detailImages[index]
    
    // 如果图片已存在于服务器（有id），需要调用后端API删除
    if (image.id && !image.file) {
        try {
            await deleteGoodsDetailImage(editForm.value.id, image.id)
            showToast('success', '删除成功', '详情照片已从服务器删除')
        } catch (error) {
            showToast('error', '删除失败', error.message || '无法删除详情照片')
            return
        }
    }
    
    // 从本地数组中移除
    editForm.value.detailImages.splice(index, 1)
    if (editForm.value.detailImages.length === 0) {
        editForm.value.detailImages.push({ file: null, preview: null, url: null, id: null })
    }
}

/**
 * 处理详情照片选择
 * @param {Event} event - 文件选择事件
 * @param {number} index - 索引
 */
const handleDetailImageSelect = (event, index) => {
    const file = event.target.files[0]
    if (!file) return
    
    const validTypes = ['image/jpeg', 'image/png', 'image/gif', 'image/webp']
    if (!validTypes.includes(file.type)) {
        showToast('error', '格式错误', '请上传 JPG、PNG、GIF 或 WebP 格式的图片')
        event.target.value = ''
        return
    }
    
    const maxSize = 5 * 1024 * 1024
    if (file.size > maxSize) {
        showToast('error', '文件过大', '图片大小不能超过 5MB')
        event.target.value = ''
        return
    }
    
    const reader = new FileReader()
    reader.onload = (e) => {
        editForm.value.detailImages[index] = {
            file: file,
            preview: e.target.result,
            url: null,
            id: null
        }
    }
    reader.readAsDataURL(file)
}

/**
 * 处理图片选择
 * @param {Event} event - 文件选择事件
 * @param {string} type - 图片类型：big/small
 * @param {number} index - 索引
 * @param {string} formType - 表单类型：add/edit
 */
const handleImageSelect = (event, type, index, formType) => {
    const file = event.target.files[0]
    if (!file) return
    
    const validTypes = ['image/jpeg', 'image/png', 'image/gif', 'image/webp']
    if (!validTypes.includes(file.type)) {
        showToast('error', '格式错误', '请上传 JPG、PNG、GIF 或 WebP 格式的图片')
        event.target.value = ''
        return
    }
    
    const maxSize = 5 * 1024 * 1024
    if (file.size > maxSize) {
        showToast('error', '文件过大', '图片大小不能超过 5MB')
        event.target.value = ''
        return
    }
    
    const reader = new FileReader()
    reader.onload = (e) => {
        const imageData = {
            file: file,
            preview: e.target.result,
            url: null
        }
        
        if (formType === 'add') {
            if (type === 'big') {
                addForm.value.bigImages[index] = imageData
            } else {
                addForm.value.smallImages[index] = imageData
            }
        } else {
            if (type === 'big') {
                editForm.value.bigImages[index] = imageData
            } else {
                editForm.value.smallImages[index] = imageData
            }
        }
    }
    reader.readAsDataURL(file)
}

/**
 * 添加商品属性
 */
const addAttribute = () => {
    addForm.value.attributes.push({
        name: '',
        value: '',
        _type: 'static'
    })
}

/**
 * 移除商品属性
 * @param {number} index - 属性索引
 */
const removeAttribute = (index) => {
    addForm.value.attributes.splice(index, 1)
}

/**
 * 添加编辑弹窗的商品属性
 */
const addEditAttribute = () => {
    editForm.value.attributes.push({
        name: '',
        value: '',
        _type: 'static'
    })
}

/**
 * 移除编辑弹窗的商品属性
 * @param {number} index - 属性索引
 */
const removeEditAttribute = (index) => {
    editForm.value.attributes.splice(index, 1)
}

/**
 * 显示属性预览弹窗
 */
const showAttributePreview = () => {
    viewAttributesDialogVisible.value = true
}

/**
 * 显示分类预设属性弹窗
 */
const showCategoryAttributes = async () => {
    if (!addForm.value.cid_three) {
        showToast('warning', '提示', '请先选择商品分类')
        return
    }
    
    viewCategoryAttributesDialogVisible.value = true
    categoryAttributesLoading.value = true
    
    try {
        console.log('请求分类属性，分类 ID:', addForm.value.cid_three)
        const res = await getAttributeList(addForm.value.cid_three)
        console.log('分类属性响应:', res)
        
        if (res && res.attribute_list) {
            categoryAttributes.value = res.attribute_list
        } else if (res && res.data && res.data.attribute_list) {
            categoryAttributes.value = res.data.attribute_list
        } else {
            categoryAttributes.value = []
            showToast('warning', '提示', '该分类下暂无预设属性')
        }
    } catch (error) {
        console.error('获取分类属性失败:', error)
        console.error('错误详情:', error.response?.data || error.message)
        
        // 如果是 401 错误，说明未登录或 token 过期
        if (error.response?.status === 401) {
            showToast('error', '错误', '登录已过期，请重新登录')
        } else if (error.response?.status === 404) {
            showToast('error', '错误', error.response?.data?.message || '分类不存在')
        } else {
            showToast('error', '获取失败', error.response?.data?.message || error.message || '无法获取分类属性')
        }
        categoryAttributes.value = []
    } finally {
        categoryAttributesLoading.value = false
    }
}

/**
 * 使用分类预设属性
 * @param {Object} attr - 属性对象
 */
const useAttribute = (attr) => {
    addForm.value.attributes.push({
        name: attr.name,
        value: '',
        _type: attr._type
    })
    showToast('success', '添加成功', `已添加属性"${attr.name}"`)
}

/**
 * 获取属性类型名称
 * @param {string} type - 属性类型
 * @returns {string} 类型名称
 */
const getTypeName = (type) => {
    const typeMap = {
        'static': '静态',
        'dynamic': '动态',
        'input': '输入'
    }
    return typeMap[type] || type
}

/**
 * 显示Toast消息提示
 * @param {string} type - 消息类型：success/error/warning/info
 * @param {string} title - 标题
 * @param {string} message - 消息内容
 * @param {number} duration - 显示时长（毫秒）
 * @description Toast组件内部自动管理定时器和进度条同步，支持快速连续操作
 */
const showToast = (type, title, message, duration = 3000) => {
    toastState.value = {
        visible: true,
        type,
        title,
        message,
        duration
    }
}

/**
 * 显示确认对话框
 * @param {Object} options - 对话框配置
 * @param {string} options.title - 标题
 * @param {string} options.message - 消息内容
 * @param {string} options.confirmText - 确认按钮文字
 * @param {string} options.iconType - 图标类型：danger/warning/info/success
 * @param {Function} options.callback - 确认回调函数
 */
const showConfirm = (options) => {
    confirmState.value = {
        visible: true,
        title: options.title || '确认操作',
        message: options.message || '',
        confirmText: options.confirmText || '确定',
        iconType: options.iconType || 'danger',
        loading: false,
        callback: options.callback || null
    }
}

/**
 * 处理确认对话框的确认操作
 */
const handleConfirmAction = () => {
    if (confirmState.value.callback) {
        confirmState.value.callback()
    }
}

/**
 * 格式化价格显示
 * @param {number} price - 价格
 * @returns {string} 格式化后的价格字符串
 */
const formatPrice = (price) => {
    if (price === null || price === undefined) return '0.00'
    return parseFloat(price).toFixed(2)
}

/**
 * 格式化日期显示
 * @param {string} dateStr - 日期字符串
 * @returns {string} 格式化后的日期字符串
 */
const formatDate = (dateStr) => {
    if (!dateStr) return '-'
    const date = new Date(dateStr)
    const year = date.getFullYear()
    const month = String(date.getMonth() + 1).padStart(2, '0')
    const day = String(date.getDate()).padStart(2, '0')
    const hours = String(date.getHours()).padStart(2, '0')
    const minutes = String(date.getMinutes()).padStart(2, '0')
    return `${year}-${month}-${day} ${hours}:${minutes}`
}

/**
 * 获取库存状态样式类名
 * @param {number} stock - 库存数量
 * @returns {string} 样式类名
 */
const getStockClass = (stock) => {
    if (stock <= 0) return 'stock-out'
    if (stock < 10) return 'stock-low'
    return 'stock-normal'
}

/**
 * 处理图片加载错误
 * @param {Event} event - 错误事件
 */
const handleImageError = (event) => {
    event.target.src = defaultImage
}

/**
 * 处理全选/取消全选
 */
const handleSelectAll = () => {
    if (selectAll.value) {
        selectedIds.value = goodsList.value.map(item => item.id)
    } else {
        selectedIds.value = []
    }
}

/**
 * 刷新列表
 */
const handleRefresh = () => {
    fetchGoodsList()
}

/**
 * 搜索商品
 */
const handleSearch = () => {
    currentPage.value = 1
    fetchGoodsList()
}

/**
 * 重置筛选条件
 */
const handleReset = () => {
    filterForm.value = {
        name: '',
        category: '',
        status: '',
        minPrice: null,
        maxPrice: null,
        isPromote: ''
    }
    currentPage.value = 1
    fetchGoodsList()
}

/**
 * 处理每页数量变化
 */
const handlePageSizeChange = () => {
    currentPage.value = 1
    fetchGoodsList()
}

/**
 * 切换页码
 * @param {number} page - 目标页码
 */
const changePage = (page) => {
    currentPage.value = page
    fetchGoodsList()
}

/**
 * 打开添加商品弹窗
 */
const handleAddGoods = async () => {
    addForm.value = {
        name: '',
        cid_three: '',
        price: null,
        stock: null,
        state: 1,
        hot: 0,
        is_promote: 0,
        promote_price: null,
        promote_start_time: '',
        promote_end_time: '',
        hot_number: null,
        description: '',
        bigImages: [{ file: null, preview: null, url: null }],
        smallImages: [{ file: null, preview: null, url: null }],
        attributes: []
    }
    addDialogVisible.value = true
}

/**
 * 提交添加商品表单
 */
const submitAddGoods = async () => {
    if (!addForm.value.name) {
        showToast('error', '错误', '请输入商品名称')
        return
    }
    if (!addForm.value.cid_three) {
        showToast('error', '错误', '请选择商品分类')
        return
    }
    if (!addForm.value.price || addForm.value.price <= 0) {
        showToast('error', '错误', '请输入有效的商品价格')
        return
    }
    if (!addForm.value.stock || addForm.value.stock < 0) {
        showToast('error', '错误', '请输入有效的商品库存')
        return
    }
    if (addForm.value.is_promote === 1) {
        if (!addForm.value.promote_price || addForm.value.promote_price <= 0) {
            showToast('error', '错误', '请输入有效的促销价格')
            return
        }
        if (!addForm.value.promote_start_time) {
            showToast('error', '错误', '请选择促销开始时间')
            return
        }
        if (!addForm.value.promote_end_time) {
            showToast('error', '错误', '请选择促销结束时间')
            return
        }
    }
    
    addFormLoading.value = true
    try {
        const attributesFiltered = addForm.value.attributes.filter(attr => attr.name && attr.name.trim())
        
        const submitData = {
            name: addForm.value.name,
            cid_three: addForm.value.cid_three,
            price: addForm.value.price,
            stock: addForm.value.stock,
            state: addForm.value.state,
            hot: addForm.value.hot,
            is_promote: addForm.value.is_promote,
            description: addForm.value.description,
            attributes: attributesFiltered
        }
        if (addForm.value.is_promote === 1) {
            submitData.promote_price = addForm.value.promote_price
            submitData.promote_start_time = addForm.value.promote_start_time.replace('T', ' ') + ':00'
            submitData.promote_end_time = addForm.value.promote_end_time.replace('T', ' ') + ':00'
            if (addForm.value.hot_number !== null && addForm.value.hot_number !== undefined) {
                submitData.hot_number = addForm.value.hot_number
            }
        }
        
        console.log('提交的商品数据:', submitData)
        const res = await addGoods(submitData)
        console.log('添加商品返回结果:', res)
        const goodsId = res?.data?.id || res?.id
        console.log('获取到的商品 ID:', goodsId)
        
        if (goodsId) {
            const bigImageFiles = addForm.value.bigImages.filter(img => img.file)
            const smallImageFiles = addForm.value.smallImages.filter(img => img.file)
            
            for (const img of bigImageFiles) {
                try {
                    await uploadGoodsImage(goodsId, img.file, 'big')
                } catch (uploadError) {
                    console.error('上传大照片失败:', uploadError)
                }
            }
            
            for (const img of smallImageFiles) {
                try {
                    await uploadGoodsImage(goodsId, img.file, 'small')
                } catch (uploadError) {
                    console.error('上传小照片失败:', uploadError)
                }
            }
        }
        
        showToast('success', '添加成功', '商品已成功添加')
        addDialogVisible.value = false
        fetchGoodsList()
    } catch (error) {
        console.error('添加商品错误:', error)
        showToast('error', '添加失败', error.message || '操作失败')
    } finally {
        addFormLoading.value = false
    }
}

/**
 * 查看商品详情
 * @param {Object} item - 商品信息
 */
const handleView = async (item) => {
    detailDialogVisible.value = true
    detailLoading.value = true
    try {
        const res = await getGoodsDetail(item.id)
        console.log('商品详情接口返回的数据:', res)
        if (res) {
            let detailRes = res
            console.log('商品详情实际数据:', detailRes)
            
            // 处理商品详情的图片URL
            detailRes = processItemImages(detailRes)
            
            // 优先使用后端返回的分类名称
            let categoryName = detailRes.category_name || '-'
            
            detailData.value = {
                id: detailRes.id || '-',
                name: detailRes.name || '-',
                cid_three: detailRes.cid_three,
                categoryName: categoryName,
                price: detailRes.price !== undefined && detailRes.price !== null ? detailRes.price : 0,
                number: detailRes.number !== undefined && detailRes.number !== null ? detailRes.number : 0,
                state: detailRes.state !== undefined && detailRes.state !== null ? (parseInt(detailRes.state) || 0) : 0,
                hot: detailRes.hot !== undefined && detailRes.hot !== null ? detailRes.hot : 0,
                introduction: detailRes.introduction || '',
                big_img: detailRes.big_img || '',
                small_img: detailRes.small_img || '',
                attributes: detailRes.attributes || [],
                detail_images: detailRes.detail_images || [],
                is_promote: detailRes.is_promote !== undefined ? parseInt(detailRes.is_promote) : 0,
                promote_price: detailRes.promote_price || null,
                promote_start_time: detailRes.promote_start_time || null,
                promote_end_time: detailRes.promote_end_time || null,
                hot_number: detailRes.hot_number !== undefined && detailRes.hot_number !== null ? detailRes.hot_number : null
            }
            console.log('前端处理的详情数据:', detailData.value)
        }
    } catch (error) {
        console.error('获取商品详情失败:', error)
        showToast('error', '获取失败', error.message || '无法获取商品详情')
        detailDialogVisible.value = false
    } finally {
        detailLoading.value = false
    }
}

/**
 * 编辑商品
 * @param {Object} item - 商品信息
 */
const handleEdit = async (item) => {
    const bigImageUrls = item.big_img ? item.big_img.split(',').filter(img => img.trim()) : []
    const smallImageUrls = item.small_img ? item.small_img.split(',').filter(img => img.trim()) : []
    const isPromote = item.is_promote !== undefined ? parseInt(item.is_promote) : 0
    let promoteStartTime = ''
    let promoteEndTime = ''
    if (item.promote_start_time) {
        promoteStartTime = item.promote_start_time.replace(' ', 'T').substring(0, 16)
    }
    if (item.promote_end_time) {
        promoteEndTime = item.promote_end_time.replace(' ', 'T').substring(0, 16)
    }
    
    const bigImages = bigImageUrls.length > 0 
        ? bigImageUrls.map(url => ({ file: null, preview: null, url: getFullImageUrl(url) })) 
        : [{ file: null, preview: null, url: null }]
    const smallImages = smallImageUrls.length > 0 
        ? smallImageUrls.map(url => ({ file: null, preview: null, url: getFullImageUrl(url) })) 
        : [{ file: null, preview: null, url: null }]
    
    // 加载详情照片
    let detailImages = [{ file: null, preview: null, url: null, id: null }]
    try {
        const detailImagesRes = await getGoodsDetailImages(item.id)
        if (detailImagesRes && detailImagesRes.images && detailImagesRes.images.length > 0) {
            detailImages = detailImagesRes.images.map(img => ({
                file: null,
                preview: null,
                url: getFullImageUrl(img.image_url),
                id: img.id
            }))
        }
    } catch (error) {
        console.error('加载详情照片失败:', error)
    }
    
    editForm.value = {
        id: item.id,
        name: item.name,
        cid_three: item.categoryId || item.cid_three || '',
        price: item.price,
        number: item.stock || item.number,
        state: item.status !== undefined ? item.status : (item.state !== undefined ? item.state : 1),
        hot: item.hot !== undefined && item.hot !== null ? item.hot : 0,
        is_promote: isPromote,
        promote_price: item.promote_price || null,
        promote_start_time: promoteStartTime,
        promote_end_time: promoteEndTime,
        hot_number: item.hot_number !== undefined && item.hot_number !== null ? item.hot_number : null,
        description: item.introduction || item.description || '',
        bigImages: bigImages,
        smallImages: smallImages,
        detailImages: detailImages,
        attributes: item.attributes || [],
        categoryAttributes: []
    }
    editDialogVisible.value = true
    
    if (editForm.value.cid_three) {
        await loadEditCategoryAttributes()
    }
}

/**
 * 加载编辑弹窗的分类属性（带关联状态）
 */
const loadEditCategoryAttributes = async () => {
    if (!editForm.value.cid_three) {
        showToast('warning', '提示', '请先选择商品分类')
        return
    }
    
    editAttributesLoading.value = true
    try {
        const res = await getGoodsAttributeList(editForm.value.id)
        console.log('商品属性关联列表响应:', res)
        
        if (res && res.attribute_list) {
            editForm.value.categoryAttributes = res.attribute_list.map(attr => ({
                ...attr,
                is_linked: attr.is_linked || false,
                custom_value: attr.custom_value || ''
            }))
        } else {
            editForm.value.categoryAttributes = []
        }
    } catch (error) {
        console.error('加载商品属性关联列表失败:', error)
        showToast('error', '加载失败', error.message || '无法加载属性列表')
        editForm.value.categoryAttributes = []
    } finally {
        editAttributesLoading.value = false
    }
}

/**
 * 处理属性关联状态变更
 * @param {Object} attr - 属性对象
 */
const handleAttributeLinkChange = async (attr) => {
    if (!editForm.value.id) {
        showToast('warning', '提示', '请先保存商品基本信息')
        return
    }
    
    try {
        if (attr.is_linked) {
            const data = {}
            if (attr.custom_value) {
                data.attr_value = attr.custom_value
            }
            await linkGoodsAttribute(editForm.value.id, attr.id, data)
            showToast('success', '关联成功', `已关联属性"${attr.name}"`)
        } else {
            await unlinkGoodsAttribute(editForm.value.id, attr.id)
            showToast('success', '移除成功', `已移除属性"${attr.name}"的关联`)
            attr.custom_value = ''
        }
    } catch (error) {
        console.error('属性关联操作失败:', error)
        attr.is_linked = !attr.is_linked
        showToast('error', '操作失败', error.message || '属性关联操作失败')
    }
}

/**
 * 提交编辑商品表单
 */
const submitEditGoods = async () => {
    if (!editForm.value.name) {
        showToast('error', '错误', '请输入商品名称')
        return
    }
    if (!editForm.value.cid_three) {
        showToast('error', '错误', '请选择商品分类')
        return
    }
    if (!editForm.value.price || editForm.value.price <= 0) {
        showToast('error', '错误', '请输入有效的商品价格')
        return
    }
    if (editForm.value.number === null || editForm.value.number < 0) {
        showToast('error', '错误', '请输入有效的商品库存')
        return
    }
    if (editForm.value.is_promote === 1) {
        if (!editForm.value.promote_price || editForm.value.promote_price <= 0) {
            showToast('error', '错误', '请输入有效的促销价格')
            return
        }
        if (!editForm.value.promote_start_time) {
            showToast('error', '错误', '请选择促销开始时间')
            return
        }
        if (!editForm.value.promote_end_time) {
            showToast('error', '错误', '请选择促销结束时间')
            return
        }
    }
    
    editFormLoading.value = true
    try {
        const bigImageFiles = editForm.value.bigImages.filter(img => img.file)
        const smallImageFiles = editForm.value.smallImages.filter(img => img.file)
        const detailImageFiles = editForm.value.detailImages.filter(img => img.file)
        
        for (const img of bigImageFiles) {
            try {
                await uploadGoodsImage(editForm.value.id, img.file, 'big')
            } catch (uploadError) {
                console.error('上传大照片失败:', uploadError)
            }
        }
        
        for (const img of smallImageFiles) {
            try {
                await uploadGoodsImage(editForm.value.id, img.file, 'small')
            } catch (uploadError) {
                console.error('上传小照片失败:', uploadError)
            }
        }
        
        // 上传详情照片
        for (const img of detailImageFiles) {
            try {
                await uploadGoodsDetailImage(editForm.value.id, img.file)
            } catch (uploadError) {
                console.error('上传详情照片失败:', uploadError)
            }
        }
        
        const attributesFiltered = editForm.value.attributes.filter(attr => attr.name && attr.name.trim())
        
        const submitData = {
            name: editForm.value.name,
            cid_three: editForm.value.cid_three,
            price: editForm.value.price,
            number: editForm.value.number,
            state: editForm.value.state,
            hot: editForm.value.hot,
            is_promote: editForm.value.is_promote,
            description: editForm.value.description,
            attributes: attributesFiltered
        }
        if (editForm.value.is_promote === 1) {
            submitData.promote_price = editForm.value.promote_price
            submitData.promote_start_time = editForm.value.promote_start_time.replace('T', ' ') + ':00'
            submitData.promote_end_time = editForm.value.promote_end_time.replace('T', ' ') + ':00'
            if (editForm.value.hot_number !== null && editForm.value.hot_number !== undefined) {
                submitData.hot_number = editForm.value.hot_number
            }
        }
        await updateGoods(editForm.value.id, submitData)
        showToast('success', '更新成功', '商品信息已更新')
        editDialogVisible.value = false
        fetchGoodsList()
    } catch (error) {
        showToast('error', '更新失败', error.message || '操作失败')
    } finally {
        editFormLoading.value = false
    }
}

/**
 * 切换商品上下架状态（简易切换，无需确认）
 * @param {Object} item - 商品信息
 */
const handleToggleStatus = async (item) => {
    // 防重复提交：检查是否正在切换中
    if (togglingGoodsIds.value.has(item.id)) {
        return
    }
    
    const currentStatus = Number(item.status) || Number(item.state) || 0
    const action = currentStatus === 1 ? '下架' : '上架'
    
    // 添加到正在切换集合
    togglingGoodsIds.value.add(item.id)
    
    try {
        await toggleGoodsStatus(item.id)
        showToast('success', `${action}成功`, `商品已${action}`)
        // 立即更新本地数据，无需刷新整个列表
        const goodsItem = goodsList.value.find(g => g.id === item.id)
        if (goodsItem) {
            goodsItem.status = currentStatus === 1 ? 0 : 1
            goodsItem.state = currentStatus === 1 ? '0' : '1'
        }
    } catch (error) {
        showToast('error', `${action}失败`, error.message || '操作失败')
    } finally {
        // 从正在切换集合中移除
        togglingGoodsIds.value.delete(item.id)
    }
}

/**
 * 删除商品
 * @param {Object} item - 商品信息
 */
const handleDelete = async (item) => {
    showConfirm({
        title: '删除确认',
        message: `确定要删除商品"${item.name}"吗？此操作不可撤销。`,
        confirmText: '确认删除',
        iconType: 'danger',
        callback: async () => {
            confirmState.value.loading = true
            try {
                await deleteGoods(item.id)
                showToast('success', '删除成功', '商品已删除')
                confirmState.value.visible = false
                fetchGoodsList()
            } catch (error) {
                showToast('error', '删除失败', error.message || '操作失败')
            } finally {
                confirmState.value.loading = false
            }
        }
    })
}

/**
 * 批量上架
 */
const handleBatchOn = async () => {
    showConfirm({
        title: '批量上架',
        message: `确定要上架选中的 ${selectedIds.value.length} 个商品吗？`,
        confirmText: '确认上架',
        iconType: 'info',
        callback: async () => {
            confirmState.value.loading = true
            try {
                await batchGoodsOperation({
                    goods_ids: selectedIds.value,
                    action: 'Batch_on'
                })
                showToast('success', '上架成功', `已上架 ${selectedIds.value.length} 个商品`)
                selectedIds.value = []
                selectAll.value = false
                confirmState.value.visible = false
                fetchGoodsList()
            } catch (error) {
                showToast('error', '上架失败', error.message || '操作失败')
            } finally {
                confirmState.value.loading = false
            }
        }
    })
}

/**
 * 批量下架
 */
const handleBatchOff = async () => {
    showConfirm({
        title: '批量下架',
        message: `确定要下架选中的 ${selectedIds.value.length} 个商品吗？`,
        confirmText: '确认下架',
        iconType: 'warning',
        callback: async () => {
            confirmState.value.loading = true
            try {
                await batchGoodsOperation({
                    goods_ids: selectedIds.value,
                    action: 'Batch_off'
                })
                showToast('success', '下架成功', `已下架 ${selectedIds.value.length} 个商品`)
                selectedIds.value = []
                selectAll.value = false
                confirmState.value.visible = false
                fetchGoodsList()
            } catch (error) {
                showToast('error', '下架失败', error.message || '操作失败')
            } finally {
                confirmState.value.loading = false
            }
        }
    })
}

/**
 * 批量删除
 */
const handleBatchDelete = async () => {
    showConfirm({
        title: '批量删除',
        message: `确定要删除选中的 ${selectedIds.value.length} 个商品吗？此操作不可撤销。`,
        confirmText: '确认删除',
        iconType: 'danger',
        callback: async () => {
            confirmState.value.loading = true
            try {
                await batchGoodsOperation({
                    goods_ids: selectedIds.value,
                    action: 'delete'
                })
                showToast('success', '删除成功', `已删除 ${selectedIds.value.length} 个商品`)
                selectedIds.value = []
                selectAll.value = false
                confirmState.value.visible = false
                fetchGoodsList()
            } catch (error) {
                showToast('error', '删除失败', error.message || '操作失败')
            } finally {
                confirmState.value.loading = false
            }
        }
    })
}

/**
 * 处理单个商品的图片URL，将相对路径转换为完整URL
 * @param {Object} item - 商品对象
 * @returns {Object} 处理后的商品对象
 */
const processItemImages = (item) => {
    const processed = { ...item }
    console.log('处理前的图片:', processed.image, processed.big_img, processed.small_img)
    // 处理 image 字段：只取第一张图片用于列表显示
    if (processed.image) {
        const imageUrls = processed.image.split(',').map(url => url.trim()).filter(Boolean)
        if (imageUrls.length > 0) {
            processed.image = getFullImageUrl(imageUrls[0])
        }
    }
    if (processed.big_img) {
        const urls = processed.big_img.split(',').map(url => getFullImageUrl(url.trim())).filter(Boolean)
        processed.big_img = urls.join(',')
    }
    if (processed.small_img) {
        const urls = processed.small_img.split(',').map(url => getFullImageUrl(url.trim())).filter(Boolean)
        processed.small_img = urls.join(',')
    }
    console.log('处理后的图片:', processed.image, processed.big_img, processed.small_img)
    return processed
}

/**
 * 获取商品列表数据
 * @description 从后端API获取商品列表
 */
const fetchGoodsList = async () => {
    loading.value = true
    try {
        const params = {
            pnum: currentPage.value,
            psize: pageSize.value
        }
        
        if (filterForm.value.name) {
            params.name = filterForm.value.name
        }
        if (filterForm.value.category) {
            params.category_id = filterForm.value.category
        }
        if (filterForm.value.status !== '') {
            params.status = filterForm.value.status
        }
        if (filterForm.value.minPrice) {
            params.min_price = filterForm.value.minPrice
        }
        if (filterForm.value.maxPrice) {
            params.max_price = filterForm.value.maxPrice
        }
        if (filterForm.value.isPromote !== '') {
            params.is_promote = filterForm.value.isPromote
        }
        
        console.log('=== 请求商品列表 ===')
        console.log('请求参数:', params)
        const res = await getGoodsList(params)
        console.log('=== 商品列表响应 ===')
        console.log('响应数据:', res)
        console.log('res.goods_list:', res?.goods_list)
        console.log('res.total:', res?.total)
        console.log('res.status:', res?.status)
        
        if (res) {
            let list = res.goods_list || res.data?.goods_list || res.data?.list || []
            console.log('解析后的商品列表:', list)
            // 预处理所有商品的图片 URL
            list = list.map(item => processItemImages(item))
            goodsList.value = list
            total.value = res.total || res.data?.total || 0
        } else {
            goodsList.value = []
            total.value = 0
        }
    } catch (error) {
        console.error('获取商品列表失败:', error)
        console.error('错误详情:', error.response?.data || error.message)
        showToast('error', '获取失败', error.message || '无法加载商品数据')
        goodsList.value = []
        total.value = 0
    } finally {
        loading.value = false
    }
}

/**
 * 防抖处理后的搜索函数
 * @description 当筛选条件变化时，自动触发搜索，重置到第一页
 */
const debouncedSearch = debounce(() => {
    currentPage.value = 1
    fetchGoodsList()
}, 500)

/**
 * 监听筛选条件变化，自动触发搜索
 * @description 监听所有筛选条件，变化时自动刷新数据
 */
watch(
    () => [
        filterForm.value.name,
        filterForm.value.category,
        filterForm.value.status,
        filterForm.value.minPrice,
        filterForm.value.maxPrice,
        filterForm.value.isPromote
    ],
    () => {
        debouncedSearch()
    }
)

onMounted(() => {
    fetchGoodsList()
})
</script>

<style scoped>
.goods-list-content {
    font-family: 'Microsoft YaHei', sans-serif;
    flex: 1;
    display: flex;
    flex-direction: column;
    background-color: #f5f7fa;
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
    padding: 20px 24px;
    background: linear-gradient(135deg, #fff 0%, #f8fafc 100%);
    border-radius: 12px;
    margin-bottom: 20px;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.04);
}

.header-left h3 {
    font-size: 20px;
    font-weight: 600;
    color: #1a1a2e;
    margin: 0 0 4px 0;
}

.header-desc {
    font-size: 13px;
    color: #8c8c8c;
}

.header-actions {
    display: flex;
    gap: 12px;
}

.refresh-btn,
.add-btn {
    display: flex;
    align-items: center;
    gap: 6px;
    padding: 10px 18px;
    border: none;
    border-radius: 8px;
    font-size: 14px;
    font-weight: 500;
    cursor: pointer;
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
}

.refresh-btn {
    background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%);
    color: #495057;
    border: 1px solid #dee2e6;
}

.refresh-btn:hover:not(:disabled) {
    background: linear-gradient(135deg, #e9ecef 0%, #f8f9fa 100%);
    transform: translateY(-1px);
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
}

.refresh-btn:disabled {
    opacity: 0.6;
    cursor: not-allowed;
}

.add-btn {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    box-shadow: 0 4px 12px rgba(102, 126, 234, 0.3);
}

.add-btn:hover {
    background: linear-gradient(135deg, #764ba2 0%, #667eea 100%);
    transform: translateY(-2px);
    box-shadow: 0 6px 16px rgba(102, 126, 234, 0.4);
}

.filter-section {
    background: white;
    border-radius: 12px;
    padding: 20px 24px;
    margin-bottom: 20px;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.04);
}

.filter-row {
    display: flex;
    flex-wrap: nowrap;
    gap: 20px;
    margin-bottom: 16px;
    align-items: flex-end;
}

.filter-item {
    display: flex;
    flex-direction: column;
    gap: 8px;
    flex: 0 0 180px;
}

.filter-item.wide {
    flex: 0 0 280px;
}

.filter-item:first-child {
    flex: 1;
    min-width: 200px;
}

.filter-label {
    font-size: 13px;
    font-weight: 500;
    color: #374151;
}

.filter-input,
.filter-select {
    padding: 10px 14px;
    border: 2px solid #e5e7eb;
    border-radius: 8px;
    font-size: 14px;
    width: 100%;
    box-sizing: border-box;
    height: 42px;
    transition: all 0.3s ease;
    background: #fff;
}

.filter-input:focus,
.filter-select:focus {
    outline: none;
    border-color: #667eea;
    box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
}

.filter-input::placeholder {
    color: #9ca3af;
}

.price-range {
    display: flex;
    align-items: center;
    gap: 8px;
    width: 100%;
}

.price-input {
    flex: 1;
    min-width: 0;
}

.price-separator {
    color: #9ca3af;
    font-weight: 500;
}

.filter-actions {
    display: flex;
    gap: 12px;
}

.search-btn,
.reset-btn {
    display: flex;
    align-items: center;
    gap: 6px;
    padding: 10px 20px;
    border: none;
    border-radius: 8px;
    font-size: 14px;
    font-weight: 500;
    cursor: pointer;
    transition: all 0.3s ease;
}

.search-btn {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    box-shadow: 0 4px 12px rgba(102, 126, 234, 0.3);
}

.search-btn:hover {
    transform: translateY(-2px);
    box-shadow: 0 6px 16px rgba(102, 126, 234, 0.4);
}

.reset-btn {
    background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%);
    color: #495057;
    border: 1px solid #dee2e6;
}

.reset-btn:hover {
    background: linear-gradient(135deg, #e9ecef 0%, #f8f9fa 100%);
    transform: translateY(-1px);
}

.table-container {
    flex: 1;
    background: white;
    border-radius: 12px;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.04);
    overflow: auto;
    position: relative;
}

.loading-overlay {
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background: rgba(255, 255, 255, 0.85);
    backdrop-filter: blur(2px);
    display: flex;
    justify-content: center;
    align-items: center;
    z-index: 10;
}

.loading-spinner {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 16px;
    color: #8c8c8c;
}

.spinner {
    width: 40px;
    height: 40px;
    border: 3px solid #f0f0f0;
    border-top-color: #667eea;
    border-radius: 50%;
    animation: spin 0.8s linear infinite;
}

@keyframes spin {
    to { transform: rotate(360deg); }
}

.loading-spin {
    animation: spin 1s linear infinite;
}

.goods-table {
    width: 100%;
    border-collapse: collapse;
}

.goods-table thead th {
    background: linear-gradient(135deg, #f8fafc 0%, #f1f5f9 100%);
    padding: 16px 12px;
    text-align: left;
    font-size: 13px;
    font-weight: 600;
    color: #374151;
    border-bottom: 2px solid #e5e7eb;
    white-space: nowrap;
}

.goods-table tbody tr {
    transition: background-color 0.2s ease;
}

.goods-table tbody tr:hover {
    background-color: #f8fafc;
}

.goods-table tbody td {
    padding: 16px 12px;
    font-size: 14px;
    color: #1a1a2e;
    border-bottom: 1px solid #f0f0f0;
    vertical-align: middle;
}

.col-checkbox {
    width: 50px;
    text-align: center;
}

.col-checkbox input[type="checkbox"] {
    width: 16px;
    height: 16px;
    cursor: pointer;
}

.col-image {
    width: 80px;
}

.goods-image {
    width: 60px;
    height: 60px;
    border-radius: 8px;
    overflow: hidden;
    background: #f5f7fa;
    display: flex;
    align-items: center;
    justify-content: center;
    cursor: pointer;
    position: relative;
    transition: transform 0.2s ease, box-shadow 0.2s ease;
}

.goods-image:hover {
    transform: scale(1.05);
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
}

.goods-image img {
    width: 100%;
    height: 100%;
    object-fit: cover;
}

.image-preview-icon {
    position: absolute;
    top: 0;
    left: 0;
    width: 100%;
    height: 100%;
    background: rgba(0, 0, 0, 0.5);
    display: flex;
    align-items: center;
    justify-content: center;
    opacity: 0;
    transition: opacity 0.2s ease;
}

.goods-image:hover .image-preview-icon {
    opacity: 1;
}

.image-preview-icon svg {
    color: #fff;
}

.col-name {
    min-width: 200px;
}

.goods-name {
    font-weight: 500;
    color: #1a1a2e;
    margin-bottom: 4px;
}

.goods-subtitle {
    font-size: 12px;
    color: #8c8c8c;
}

.col-category {
    width: 120px;
    color: #6b7280;
}

.col-price {
    width: 120px;
}

.price-symbol {
    font-size: 12px;
    color: #ff6b6b;
}

.price-value {
    font-size: 16px;
    font-weight: 600;
    color: #ff6b6b;
}

.col-stock {
    width: 80px;
}

.col-hot {
    width: 70px;
    text-align: center;
}

.hot-value {
    display: inline-block;
    padding: 2px 8px;
    background: #f0f2f5;
    border-radius: 4px;
    font-size: 13px;
    color: #666;
}

.stock-normal {
    color: #52c41a;
    font-weight: 500;
}

.stock-low {
    color: #faad14;
    font-weight: 500;
}

.stock-out {
    color: #ff6b6b;
    font-weight: 500;
}

.col-sales {
    width: 80px;
    color: #6b7280;
}

.col-status {
    width: 80px;
}

.status-tag {
    display: inline-block;
    padding: 4px 12px;
    border-radius: 12px;
    font-size: 12px;
    font-weight: 500;
}

.status-on {
    background: linear-gradient(135deg, #d9f7be 0%, #b7eb8f 100%);
    color: #389e0d;
}

.status-off {
    background: linear-gradient(135deg, #fff1f0 0%, #ffccc7 100%);
    color: #cf1322;
}

.col-actions {
    width: 160px;
}

.action-btn {
    padding: 6px 10px;
    border: none;
    border-radius: 6px;
    cursor: pointer;
    margin-right: 6px;
    transition: all 0.2s ease;
    display: inline-flex;
    align-items: center;
    justify-content: center;
}

.action-btn:last-child {
    margin-right: 0;
}

.view-btn {
    background: linear-gradient(135deg, #e6f7ff 0%, #bae7ff 100%);
    color: #1890ff;
}

.view-btn:hover {
    background: linear-gradient(135deg, #bae7ff 0%, #91d5ff 100%);
    transform: translateY(-1px);
}

.edit-btn {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
}

.edit-btn:hover {
    transform: translateY(-1px);
    box-shadow: 0 4px 10px rgba(102, 126, 234, 0.35);
}

.status-btn {
    padding: 4px 8px;
    border: none;
    border-radius: 6px;
    cursor: pointer;
    margin-right: 4px;
    transition: all 0.2s ease;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 28px;
    height: 28px;
    flex-shrink: 0;
}

.status-on-btn {
    background: linear-gradient(135deg, #d9f7be 0%, #b7eb8f 100%);
    color: #389e0d;
    border: 1px solid #95de64;
}

.status-on-btn:hover:not(:disabled) {
    background: linear-gradient(135deg, #b7eb8f 0%, #95de64 100%);
    transform: translateY(-1px);
    box-shadow: 0 3px 8px rgba(56, 158, 13, 0.25);
}

.status-on-btn:disabled {
    opacity: 0.5;
    cursor: not-allowed;
}

.status-off-btn {
    background: linear-gradient(135deg, #fff7e6 0%, #ffecc7 100%);
    color: #fa8c16;
    border: 1px solid #ffd591;
}

.status-off-btn:hover:not(:disabled) {
    background: linear-gradient(135deg, #ffecc7 0%, #ffd591 100%);
    transform: translateY(-1px);
    box-shadow: 0 3px 8px rgba(250, 140, 22, 0.25);
}

.status-off-btn:disabled {
    opacity: 0.5;
    cursor: not-allowed;
}

.delete-btn {
    background: linear-gradient(135deg, #fff1f0 0%, #ffccc7 100%);
    color: #ff4d4f;
}

.delete-btn:hover {
    background: linear-gradient(135deg, #ffccc7 0%, #ffa39e 100%);
    transform: translateY(-1px);
}

.empty-data {
    padding: 60px 20px;
}

.empty-wrapper {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
}

.empty-icon {
    color: #d9d9d9;
    margin-bottom: 16px;
}

.empty-text {
    font-size: 15px;
    color: #8c8c8c;
    margin: 0 0 20px 0;
}

.empty-add-btn {
    padding: 10px 24px;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    border: none;
    border-radius: 8px;
    font-size: 14px;
    cursor: pointer;
    transition: all 0.3s ease;
}

.empty-add-btn:hover {
    transform: translateY(-2px);
    box-shadow: 0 6px 16px rgba(102, 126, 234, 0.4);
}

.pagination {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 16px 24px;
    background: white;
    border-radius: 12px;
    margin-top: 20px;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.04);
    flex-shrink: 0;
}

.pagination-left {
    display: flex;
    align-items: center;
    gap: 20px;
}

.batch-actions {
    display: flex;
    align-items: center;
    gap: 12px;
}

.selected-info {
    font-size: 13px;
    color: #667eea;
    font-weight: 500;
}

.batch-btn {
    padding: 6px 12px;
    border: 1px solid #d9d9d9;
    border-radius: 6px;
    background: white;
    font-size: 13px;
    cursor: pointer;
    transition: all 0.2s ease;
}

.batch-btn:hover {
    border-color: #667eea;
    color: #667eea;
}

.batch-btn.danger {
    border-color: #ff4d4f;
    color: #ff4d4f;
}

.batch-btn.danger:hover {
    background: #fff1f0;
}

.pagination-info {
    font-size: 13px;
    color: #6b7280;
}

.pagination-right {
    display: flex;
    align-items: center;
    gap: 16px;
}

.page-size-selector {
    display: flex;
    align-items: center;
    gap: 8px;
    font-size: 13px;
    color: #6b7280;
}

.page-size-select {
    padding: 6px 10px;
    border: 1px solid #d9d9d9;
    border-radius: 6px;
    font-size: 13px;
    cursor: pointer;
}

.pagination-btns {
    display: flex;
    gap: 8px;
}

.page-btn {
    padding: 8px 16px;
    background: linear-gradient(135deg, #ffffff 0%, #f8f9fa 100%);
    border: 1px solid #e0e0e0;
    border-radius: 8px;
    font-size: 13px;
    font-weight: 500;
    color: #333;
    cursor: pointer;
    transition: all 0.3s ease;
}

.page-btn:hover:not(:disabled) {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    border-color: #667eea;
    color: white;
    transform: translateY(-1px);
    box-shadow: 0 4px 12px rgba(102, 126, 234, 0.3);
}

.page-btn:disabled {
    background: linear-gradient(135deg, #f5f5f5 0%, #e8e8e8 100%);
    color: #ccc;
    cursor: not-allowed;
}

.add-goods-dialog {
    position: fixed;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background: rgba(0, 0, 0, 0.5);
    display: flex;
    justify-content: center;
    align-items: center;
    z-index: 1000;
}

.add-goods-modal {
    background: white;
    border-radius: 12px;
    width: 640px;
    max-width: 90%;
    max-height: 90vh;
    display: flex;
    flex-direction: column;
    overflow: hidden;
    box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
}

.modal-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 20px 24px;
    border-bottom: 1px solid #f0f0f0;
    background: linear-gradient(135deg, #f8fafc 0%, #fff 100%);
    flex-shrink: 0;
}

.modal-header h3 {
    margin: 0;
    font-size: 18px;
    font-weight: 600;
    color: #1a1a2e;
}

.close-btn {
    background: none;
    border: none;
    font-size: 24px;
    color: #8c8c8c;
    cursor: pointer;
    padding: 0;
    width: 32px;
    height: 32px;
    display: flex;
    align-items: center;
    justify-content: center;
    border-radius: 6px;
    transition: all 0.2s ease;
}

.close-btn:hover {
    background: #f5f5f5;
    color: #333;
}

.modal-body {
    padding: 24px;
    flex: 1;
    overflow-y: auto;
    overflow-x: hidden;
}

.form-group {
    margin-bottom: 20px;
}

.form-row {
    display: flex;
    gap: 16px;
}

.form-row .form-group {
    flex: 1;
}

.form-label {
    display: block;
    margin-bottom: 8px;
    font-size: 14px;
    font-weight: 500;
    color: #374151;
}

.form-label .required {
    color: #ff4d4f;
    margin-right: 4px;
}

.form-input,
.form-select,
.form-textarea {
    width: 100%;
    padding: 10px 14px;
    border: 2px solid #e5e7eb;
    border-radius: 8px;
    font-size: 14px;
    transition: all 0.3s ease;
    background: #fff;
    box-sizing: border-box;
}

.form-input:focus,
.form-select:focus,
.form-textarea:focus {
    outline: none;
    border-color: #667eea;
    box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
}

.form-input::placeholder,
.form-textarea::placeholder {
    color: #9ca3af;
}

.form-select {
    cursor: pointer;
    appearance: none;
    background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='12' height='12' viewBox='0 0 24 24' fill='none' stroke='%236b7280' stroke-width='2'%3E%3Cpolyline points='6 9 12 15 18 9'%3E%3C/polyline%3E%3C/svg%3E");
    background-repeat: no-repeat;
    background-position: right 12px center;
    padding-right: 36px;
}

.form-select:disabled {
    background-color: #f5f5f5;
    cursor: not-allowed;
}

.form-textarea {
    resize: vertical;
    min-height: 80px;
}

.form-hint {
    display: block;
    margin-top: 4px;
    font-size: 12px;
    color: #9ca3af;
}

.status-radio {
    display: flex;
    gap: 24px;
}

.radio-item {
    display: flex;
    align-items: center;
    gap: 8px;
    cursor: pointer;
}

.radio-item input[type="radio"] {
    width: 16px;
    height: 16px;
    cursor: pointer;
}

.radio-text {
    font-size: 14px;
    color: #374151;
}

.modal-footer {
    display: flex;
    justify-content: flex-end;
    gap: 12px;
    padding: 16px 24px;
    border-top: 1px solid #f0f0f0;
    background: #fafafa;
    flex-shrink: 0;
}

.cancel-btn,
.submit-btn {
    padding: 10px 24px;
    border: none;
    border-radius: 8px;
    font-size: 14px;
    font-weight: 500;
    cursor: pointer;
    transition: all 0.3s ease;
}

.cancel-btn {
    background: #fff;
    border: 1px solid #d9d9d9;
    color: #666;
}

.cancel-btn:hover {
    border-color: #667eea;
    color: #667eea;
}

.submit-btn {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    box-shadow: 0 4px 12px rgba(102, 126, 234, 0.3);
}

.submit-btn:hover:not(:disabled) {
    transform: translateY(-2px);
    box-shadow: 0 6px 16px rgba(102, 126, 234, 0.4);
}

.submit-btn:disabled {
    opacity: 0.7;
    cursor: not-allowed;
    transform: none;
}

.image-input-list {
    display: flex;
    flex-direction: column;
    gap: 10px;
}

.image-input-item {
    display: flex;
    align-items: center;
    gap: 8px;
    width: 100%;
}

.image-input {
    flex: 1;
    min-width: 0;
}

.remove-image-btn {
    flex-shrink: 0;
    width: 32px;
    height: 32px;
    border: none;
    border-radius: 6px;
    background: linear-gradient(135deg, #fff1f0 0%, #ffccc7 100%);
    color: #ff4d4f;
    cursor: pointer;
    display: flex;
    align-items: center;
    justify-content: center;
    transition: all 0.2s ease;
}

.remove-image-btn:hover {
    background: linear-gradient(135deg, #ffccc7 0%, #ffa39e 100%);
    transform: scale(1.05);
}

.add-image-btn {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 6px;
    padding: 10px 16px;
    border: 2px dashed #d9d9d9;
    border-radius: 8px;
    background: #fafafa;
    color: #666;
    font-size: 13px;
    cursor: pointer;
    transition: all 0.2s ease;
    width: 100%;
    box-sizing: border-box;
}

.add-image-btn:hover {
    border-color: #667eea;
    color: #667eea;
    background: #f5f7ff;
}

.image-upload-list {
    display: flex;
    flex-direction: row;
    flex-wrap: wrap;
    gap: 12px;
}

.image-upload-item {
    position: relative;
    width: 100px;
    height: 100px;
    border-radius: 8px;
    overflow: hidden;
    border: 2px solid #e5e7eb;
    background: #fafafa;
    transition: all 0.3s ease;
}

.image-upload-item:hover {
    border-color: #667eea;
    box-shadow: 0 2px 8px rgba(102, 126, 234, 0.15);
}

.image-preview-wrapper {
    width: 100%;
    height: 100%;
    position: relative;
}

.image-preview {
    width: 100%;
    height: 100%;
    object-fit: cover;
    cursor: pointer;
    transition: transform 0.2s ease;
}

.image-preview:hover {
    transform: scale(1.02);
}

.preview-icon-overlay {
    position: absolute;
    top: 0;
    left: 0;
    width: 100%;
    height: 100%;
    background: rgba(0, 0, 0, 0.4);
    display: flex;
    align-items: center;
    justify-content: center;
    opacity: 0;
    transition: opacity 0.2s ease;
    pointer-events: none;
}

.image-preview-wrapper:hover .preview-icon-overlay {
    opacity: 1;
}

.preview-icon-overlay svg {
    color: #fff;
}

.image-preview-wrapper .remove-image-btn {
    position: absolute;
    top: 4px;
    right: 4px;
    width: 24px;
    height: 24px;
    border-radius: 50%;
    background: rgba(255, 77, 79, 0.9);
    color: white;
    opacity: 0;
    transition: opacity 0.2s ease;
    z-index: 10;
}

.image-preview-wrapper:hover .remove-image-btn {
    opacity: 1;
}

.upload-area {
    width: 100%;
    height: 100%;
    display: flex;
    align-items: center;
    justify-content: center;
}

.file-input {
    display: none;
}

.upload-label {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    width: 100%;
    height: 100%;
    cursor: pointer;
    color: #8c8c8c;
    transition: all 0.2s ease;
}

.upload-label svg {
    margin-bottom: 4px;
}

.upload-label span {
    font-size: 11px;
    text-align: center;
    line-height: 1.2;
}

.upload-label:hover {
    color: #667eea;
}

.attributes-section-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 12px;
}

.attributes-section-header .form-label {
    margin-bottom: 0;
}

.add-attribute-btn {
    display: flex;
    align-items: center;
    gap: 6px;
    padding: 6px 12px;
    border: 1px solid #d9d9d9;
    border-radius: 6px;
    background: white;
    color: #666;
    font-size: 13px;
    cursor: pointer;
    transition: all 0.2s ease;
}

.add-attribute-btn:hover {
    border-color: #667eea;
    color: #667eea;
    background: #f5f7ff;
}

.attributes-list-container {
    display: flex;
    flex-direction: column;
    gap: 12px;
    min-height: 60px;
}

.attribute-edit-item {
    background: linear-gradient(135deg, #f8fafc 0%, #fff 100%);
    border: 1px solid #e5e7eb;
    border-radius: 8px;
    padding: 12px;
    transition: all 0.2s ease;
}

.attribute-edit-item:hover {
    border-color: #667eea;
    box-shadow: 0 2px 8px rgba(102, 126, 234, 0.1);
}

.attribute-edit-row {
    display: flex;
    align-items: flex-start;
    gap: 12px;
}

.attribute-edit-field {
    flex: 1;
    display: flex;
    flex-direction: column;
    gap: 6px;
}

.attribute-field-label {
    font-size: 12px;
    font-weight: 500;
    color: #6b7280;
}

.attribute-input,
.attribute-select {
    padding: 8px 12px;
    font-size: 14px;
}

.attribute-select {
    cursor: pointer;
    appearance: none;
    background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='12' height='12' viewBox='0 0 24 24' fill='none' stroke='%236b7280' stroke-width='2'%3E%3Cpolyline points='6 9 12 15 18 9'%3E%3C/polyline%3E%3C/svg%3E");
    background-repeat: no-repeat;
    background-position: right 12px center;
    padding-right: 36px;
}

.remove-attribute-btn {
    flex-shrink: 0;
    width: 36px;
    height: 36px;
    border: none;
    border-radius: 6px;
    background: linear-gradient(135deg, #fff1f0 0%, #ffccc7 100%);
    color: #ff4d4f;
    cursor: pointer;
    display: flex;
    align-items: center;
    justify-content: center;
    transition: all 0.2s ease;
    margin-top: 24px;
}

.remove-attribute-btn:hover {
    background: linear-gradient(135deg, #ffccc7 0%, #ffa39e 100%);
    transform: scale(1.05);
}

.empty-attributes-tip {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    gap: 12px;
    padding: 32px 16px;
    color: #8c8c8c;
    background: #fafafa;
    border-radius: 8px;
    border: 2px dashed #d9d9d9;
}

.empty-attributes-tip svg {
    color: #d9d9d9;
}

.empty-attributes-tip span {
    font-size: 13px;
}

.attribute-actions {
    display: flex;
    gap: 8px;
}

.view-category-attributes-btn {
    display: flex;
    align-items: center;
    gap: 6px;
    padding: 6px 12px;
    border: 1px solid #d9d9d9;
    border-radius: 6px;
    background: linear-gradient(135deg, #f0f9ff 0%, #e0f2fe 100%);
    color: #0284c7;
    font-size: 13px;
    cursor: pointer;
    transition: all 0.2s ease;
}

.view-category-attributes-btn:hover {
    background: linear-gradient(135deg, #e0f2fe 0%, #bae6fd 100%);
    border-color: #0284c7;
    transform: translateY(-1px);
    box-shadow: 0 3px 8px rgba(2, 132, 199, 0.25);
}

.view-attribute-btn {
    display: flex;
    align-items: center;
    gap: 6px;
    padding: 6px 12px;
    border: 1px solid #d9d9d9;
    border-radius: 6px;
    background: linear-gradient(135deg, #e6f7ff 0%, #bae7ff 100%);
    color: #1890ff;
    font-size: 13px;
    cursor: pointer;
    transition: all 0.2s ease;
}

.view-attribute-btn:hover {
    background: linear-gradient(135deg, #bae7ff 0%, #91d5ff 100%);
    border-color: #1890ff;
    transform: translateY(-1px);
    box-shadow: 0 3px 8px rgba(24, 144, 255, 0.25);
}

.loading-wrapper {
    display: flex;
    justify-content: center;
    align-items: center;
    padding: 48px 24px;
}

.preview-actions {
    display: flex;
    justify-content: flex-end;
    margin-top: 12px;
    padding-top: 12px;
    border-top: 1px solid #f0f0f0;
}

.use-attribute-btn {
    display: flex;
    align-items: center;
    gap: 6px;
    padding: 6px 12px;
    border: 1px solid #d9d9d9;
    border-radius: 6px;
    background: linear-gradient(135deg, #f0f9ff 0%, #e0f2fe 100%);
    color: #0284c7;
    font-size: 13px;
    cursor: pointer;
    transition: all 0.2s ease;
}

.use-attribute-btn:hover {
    background: linear-gradient(135deg, #e0f2fe 0%, #bae6fd 100%);
    border-color: #0284c7;
    transform: translateY(-1px);
    box-shadow: 0 3px 8px rgba(2, 132, 199, 0.25);
}

.view-attributes-dialog {
    position: fixed;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background: rgba(0, 0, 0, 0.5);
    display: flex;
    justify-content: center;
    align-items: center;
    z-index: 1000;
}

.view-attributes-modal {
    background: white;
    border-radius: 12px;
    width: 560px;
    max-width: 90%;
    max-height: 80vh;
    display: flex;
    flex-direction: column;
    overflow: hidden;
    box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
}

.view-attributes-modal .modal-body {
    padding: 24px;
    flex: 1;
    overflow-y: auto;
}

.attributes-preview-list {
    display: flex;
    flex-direction: column;
    gap: 16px;
}

.attribute-preview-item {
    background: linear-gradient(135deg, #f8fafc 0%, #fff 100%);
    border: 1px solid #e5e7eb;
    border-radius: 10px;
    padding: 16px;
    transition: all 0.2s ease;
}

.attribute-preview-item:hover {
    border-color: #667eea;
    box-shadow: 0 4px 12px rgba(102, 126, 234, 0.15);
    transform: translateY(-2px);
}

.preview-header {
    display: flex;
    align-items: center;
    gap: 12px;
    margin-bottom: 12px;
}

.preview-index {
    display: flex;
    align-items: center;
    justify-content: center;
    width: 28px;
    height: 28px;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    border-radius: 50%;
    font-size: 13px;
    font-weight: 600;
    flex-shrink: 0;
}

.preview-name {
    flex: 1;
    font-size: 15px;
    font-weight: 600;
    color: #1a1a2e;
}

.preview-type {
    padding: 4px 12px;
    border-radius: 12px;
    font-size: 12px;
    font-weight: 500;
    flex-shrink: 0;
}

.preview-type.type-static {
    background: linear-gradient(135deg, #e6f7ff 0%, #bae7ff 100%);
    color: #1890ff;
}

.preview-type.type-dynamic {
    background: linear-gradient(135deg, #fff7e6 0%, #ffecc7 100%);
    color: #fa8c16;
}

.preview-value {
    display: flex;
    align-items: flex-start;
    gap: 8px;
    padding-top: 12px;
    border-top: 1px solid #f0f0f0;
}

.value-label {
    font-size: 13px;
    font-weight: 500;
    color: #6b7280;
    flex-shrink: 0;
}

.value-content {
    flex: 1;
    font-size: 14px;
    color: #1a1a2e;
    word-break: break-all;
}

.empty-preview-tip {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    gap: 16px;
    padding: 48px 24px;
    color: #8c8c8c;
}

.empty-preview-tip svg {
    color: #d9d9d9;
}

.empty-preview-tip p {
    font-size: 14px;
    margin: 0;
}

.edit-goods-dialog {
    position: fixed;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background: rgba(0, 0, 0, 0.5);
    display: flex;
    justify-content: center;
    align-items: center;
    z-index: 1000;
}

.edit-goods-modal {
    background: white;
    border-radius: 12px;
    width: 640px;
    max-width: 90%;
    max-height: 90vh;
    display: flex;
    flex-direction: column;
    overflow: hidden;
    box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
}

.detail-goods-dialog {
    position: fixed;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background: rgba(0, 0, 0, 0.5);
    display: flex;
    justify-content: center;
    align-items: center;
    z-index: 1000;
}

.detail-goods-modal {
    background: white;
    border-radius: 12px;
    width: 640px;
    max-width: 90%;
    max-height: 90vh;
    display: flex;
    flex-direction: column;
    overflow: hidden;
    box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
}

.detail-goods-modal .modal-body {
    position: relative;
}

.detail-goods-modal .loading-overlay {
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background: rgba(255, 255, 255, 0.85);
    backdrop-filter: blur(2px);
    display: flex;
    justify-content: center;
    align-items: center;
    z-index: 10;
    min-height: 200px;
}

.detail-content {
    padding: 0;
}

.detail-section {
    margin-bottom: 24px;
}

.detail-section:last-child {
    margin-bottom: 0;
}

.promote-section {
    background: linear-gradient(135deg, #fff5f5 0%, #fff 100%);
    border: 1px solid #ffcdd2;
    border-radius: 12px;
    padding: 16px;
    margin-top: 16px;
}

.promote-title {
    display: flex;
    align-items: center;
    gap: 8px;
    color: #ff6b6b;
    border-bottom-color: #ffcdd2;
}

.promote-title svg {
    flex-shrink: 0;
}

.promote-price .price-symbol,
.promote-price .price-value {
    color: #ff4757;
}

.promote-price .price-value {
    font-size: 20px;
}

.promote-time {
    display: flex;
    align-items: center;
    gap: 8px;
    flex-wrap: wrap;
}

.time-range {
    background: #fff;
    padding: 4px 12px;
    border-radius: 6px;
    font-size: 13px;
    color: #666;
    border: 1px solid #e5e7eb;
}

.time-separator {
    color: #999;
    font-size: 13px;
}

.section-title {
    font-size: 15px;
    font-weight: 600;
    color: #1a1a2e;
    margin-bottom: 12px;
    padding-bottom: 8px;
    border-bottom: 2px solid #f0f0f0;
}

.detail-row {
    display: flex;
    align-items: flex-start;
    padding: 12px 0;
    border-bottom: 1px solid #f5f5f5;
}

.detail-row:last-child {
    border-bottom: none;
}

.detail-label {
    width: 100px;
    flex-shrink: 0;
    font-size: 14px;
    color: #8c8c8c;
    font-weight: 500;
}

.detail-value {
    flex: 1;
    font-size: 14px;
    color: #1a1a2e;
    word-break: break-all;
}

.detail-value.price {
    display: flex;
    align-items: center;
}

.detail-value.price .price-symbol {
    font-size: 12px;
    color: #ff6b6b;
}

.detail-value.price .price-value {
    font-size: 18px;
    font-weight: 600;
    color: #ff6b6b;
}

.detail-description {
    font-size: 14px;
    color: #4a4a4a;
    line-height: 1.8;
    background: #fafafa;
    padding: 16px;
    border-radius: 8px;
}

.detail-description.rich-content {
    white-space: normal;
    word-break: break-word;
}

.detail-description.rich-content img {
    max-width: 100%;
    height: auto;
    border-radius: 4px;
    margin: 8px 0;
}

.detail-description.rich-content p {
    margin: 0 0 12px 0;
}

.detail-description.rich-content h1,
.detail-description.rich-content h2,
.detail-description.rich-content h3,
.detail-description.rich-content h4,
.detail-description.rich-content h5,
.detail-description.rich-content h6 {
    margin: 16px 0 8px 0;
    font-weight: 600;
    color: #1f2937;
}

.detail-description.rich-content ul,
.detail-description.rich-content ol {
    padding-left: 24px;
    margin: 8px 0;
}

.detail-description.rich-content a {
    color: #1890ff;
    text-decoration: none;
}

.detail-description.rich-content a:hover {
    text-decoration: underline;
}

.detail-description.rich-content table {
    width: 100%;
    border-collapse: collapse;
    margin: 12px 0;
}

.detail-description.rich-content table td,
.detail-description.rich-content table th {
    border: 1px solid #e5e7eb;
    padding: 8px 12px;
    text-align: left;
}

.detail-description.rich-content table th {
    background: #f5f5f5;
    font-weight: 600;
}

.detail-description.rich-content blockquote {
    border-left: 4px solid #e5e7eb;
    margin: 12px 0;
    padding: 8px 16px;
    color: #6b7280;
    background: #f9fafb;
}

.detail-description.rich-content pre {
    background: #f5f5f5;
    padding: 12px;
    border-radius: 4px;
    overflow-x: auto;
    font-size: 13px;
}

.detail-description.rich-content code {
    background: #f5f5f5;
    padding: 2px 6px;
    border-radius: 3px;
    font-size: 13px;
}

.attributes-list {
    display: flex;
    flex-direction: column;
    gap: 12px;
}

.attribute-item {
    display: flex;
    align-items: center;
    padding: 12px 16px;
    background: linear-gradient(135deg, #f8fafc 0%, #fff 100%);
    border-radius: 8px;
    border: 1px solid #e5e7eb;
    transition: all 0.2s ease;
}

.attribute-item:hover {
    border-color: #667eea;
    box-shadow: 0 2px 8px rgba(102, 126, 234, 0.1);
}

.attribute-name {
    font-weight: 600;
    color: #374151;
    min-width: 100px;
    flex-shrink: 0;
}

.attribute-value {
    flex: 1;
    color: #1a1a2e;
    margin: 0 16px;
    word-break: break-all;
}

.attribute-type {
    padding: 2px 8px;
    border-radius: 4px;
    font-size: 12px;
    font-weight: 500;
}

.attribute-type.type-static {
    background: linear-gradient(135deg, #e6f7ff 0%, #bae7ff 100%);
    color: #1890ff;
}

.attribute-type.type-dynamic {
    background: linear-gradient(135deg, #fff7e6 0%, #ffecc7 100%);
    color: #fa8c16;
}

.attribute-link-item {
    background: linear-gradient(135deg, #f8fafc 0%, #fff 100%);
    border: 1px solid #e5e7eb;
    border-radius: 8px;
    padding: 12px 16px;
    margin-bottom: 12px;
    transition: all 0.2s ease;
}

.attribute-link-item:hover {
    border-color: #667eea;
    box-shadow: 0 2px 8px rgba(102, 126, 234, 0.1);
}

.attribute-link-item:last-child {
    margin-bottom: 0;
}

.attribute-link-row {
    display: flex;
    align-items: center;
    gap: 16px;
}

.attribute-checkbox {
    display: flex;
    align-items: center;
    cursor: pointer;
    flex-shrink: 0;
}

.attribute-checkbox input[type="checkbox"] {
    width: 18px;
    height: 18px;
    cursor: pointer;
    accent-color: #667eea;
}

.attribute-link-info {
    display: flex;
    align-items: center;
    gap: 12px;
    flex: 1;
    min-width: 0;
}

.attribute-link-name {
    font-weight: 600;
    color: #374151;
    min-width: 80px;
    flex-shrink: 0;
}

.attribute-link-type {
    padding: 2px 8px;
    border-radius: 4px;
    font-size: 12px;
    font-weight: 500;
    flex-shrink: 0;
}

.attribute-link-type.type-static {
    background: linear-gradient(135deg, #e6f7ff 0%, #bae7ff 100%);
    color: #1890ff;
}

.attribute-link-type.type-dynamic {
    background: linear-gradient(135deg, #fff7e6 0%, #ffecc7 100%);
    color: #fa8c16;
}

.attribute-link-value {
    flex: 1;
    max-width: 300px;
}

.attribute-value-input {
    padding: 8px 12px;
    font-size: 14px;
}

.attributes-section-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 12px;
}

.attribute-actions {
    display: flex;
    gap: 8px;
}

.view-category-attributes-btn {
    display: flex;
    align-items: center;
    gap: 6px;
    padding: 6px 12px;
    border: 1px solid #d9d9d9;
    border-radius: 6px;
    background: linear-gradient(135deg, #f0f9ff 0%, #e0f2fe 100%);
    color: #0284c7;
    font-size: 13px;
    cursor: pointer;
    transition: all 0.2s ease;
}

.view-category-attributes-btn:hover:not(:disabled) {
    background: linear-gradient(135deg, #e0f2fe 0%, #bae6fd 100%);
    border-color: #0284c7;
    transform: translateY(-1px);
    box-shadow: 0 3px 8px rgba(2, 132, 199, 0.25);
}

.view-category-attributes-btn:disabled {
    opacity: 0.6;
    cursor: not-allowed;
}

.detail-images {
    display: flex;
    flex-wrap: wrap;
    gap: 12px;
}

.detail-image-item {
    width: 120px;
    height: 120px;
    border-radius: 8px;
    overflow: hidden;
    background: #f5f7fa;
    display: flex;
    align-items: center;
    justify-content: center;
    border: 1px solid #e5e7eb;
    transition: all 0.3s ease;
    cursor: pointer;
    position: relative;
}

.detail-image-item:hover {
    transform: scale(1.05);
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.detail-image-item img {
    width: 100%;
    height: 100%;
    object-fit: cover;
}

.detail-image-overlay {
    position: absolute;
    top: 0;
    left: 0;
    width: 100%;
    height: 100%;
    background: rgba(0, 0, 0, 0.4);
    display: flex;
    align-items: center;
    justify-content: center;
    opacity: 0;
    transition: opacity 0.2s ease;
}

.detail-image-item:hover .detail-image-overlay {
    opacity: 1;
}

.detail-image-overlay svg {
    color: #fff;
}

@media (max-width: 1200px) {
    .filter-row {
        flex-wrap: wrap;
        gap: 16px;
    }
    
    .filter-item {
        flex: 1 1 200px;
    }
    
    .filter-item.wide {
        flex: 1 1 280px;
    }
    
    .attribute-edit-row {
        flex-wrap: wrap;
    }
    
    .attribute-edit-field {
        flex: 1 1 200px;
    }
}

@media (max-width: 768px) {
    .content-body {
        padding: 15px;
    }
    
    .page-header {
        flex-direction: column;
        gap: 16px;
        align-items: flex-start;
        padding: 16px;
    }
    
    .header-actions {
        width: 100%;
        justify-content: flex-end;
    }
    
    .filter-section {
        padding: 16px;
    }
    
    .filter-row {
        flex-direction: column;
    }
    
    .filter-item {
        width: 100%;
    }
    
    .filter-input,
    .filter-select {
        width: 100%;
        min-width: auto;
    }
    
    .price-range {
        flex-direction: column;
        align-items: stretch;
    }
    
    .price-input {
        width: 100%;
    }
    
    .price-separator {
        text-align: center;
        padding: 8px 0;
    }
    
    .filter-actions {
        flex-direction: column;
    }
    
    .search-btn,
    .reset-btn {
        width: 100%;
        justify-content: center;
    }
    
    .goods-table thead th,
    .goods-table tbody td {
        padding: 10px 8px;
        font-size: 12px;
    }
    
    .col-image,
    .col-checkbox {
        display: none;
    }
    
    .pagination {
        flex-direction: column;
        gap: 16px;
        padding: 16px;
    }
    
    .pagination-left,
    .pagination-right {
        width: 100%;
        flex-direction: column;
        align-items: center;
        gap: 12px;
    }
    
    .batch-actions {
        flex-wrap: wrap;
        justify-content: center;
    }
    
    .page-size-selector {
        width: 100%;
        justify-content: center;
    }
    
    .pagination-btns {
        width: 100%;
        justify-content: center;
    }
    
    .page-btn {
        padding: 8px 12px;
        font-size: 12px;
    }
}

/* 图片预览遮罩层样式 */
.image-preview-overlay {
    position: fixed;
    top: 0;
    left: 0;
    width: 100%;
    height: 100%;
    background: rgba(0, 0, 0, 0.85);
    display: flex;
    align-items: center;
    justify-content: center;
    z-index: 9999;
    animation: fadeIn 0.2s ease;
}

@keyframes fadeIn {
    from {
        opacity: 0;
    }
    to {
        opacity: 1;
    }
}

.image-preview-container {
    position: relative;
    max-width: 90vw;
    max-height: 90vh;
    display: flex;
    flex-direction: column;
    align-items: center;
    animation: scaleIn 0.2s ease;
}

@keyframes scaleIn {
    from {
        transform: scale(0.9);
        opacity: 0;
    }
    to {
        transform: scale(1);
        opacity: 1;
    }
}

.preview-close-btn {
    position: absolute;
    top: -40px;
    right: 0;
    width: 36px;
    height: 36px;
    border-radius: 50%;
    background: rgba(255, 255, 255, 0.1);
    border: none;
    cursor: pointer;
    display: flex;
    align-items: center;
    justify-content: center;
    transition: background 0.2s ease, transform 0.2s ease;
}

.preview-close-btn:hover {
    background: rgba(255, 255, 255, 0.2);
    transform: rotate(90deg);
}

.preview-close-btn svg {
    color: #fff;
}

.preview-image-wrapper {
    max-width: 90vw;
    max-height: 80vh;
    display: flex;
    align-items: center;
    justify-content: center;
    border-radius: 8px;
    overflow: hidden;
    background: #fff;
}

.preview-image {
    max-width: 100%;
    max-height: 80vh;
    object-fit: contain;
    display: block;
}

.preview-info {
    margin-top: 16px;
    text-align: center;
}

.preview-name {
    color: #fff;
    font-size: 16px;
    font-weight: 500;
    text-shadow: 0 1px 3px rgba(0, 0, 0, 0.3);
}
</style>
