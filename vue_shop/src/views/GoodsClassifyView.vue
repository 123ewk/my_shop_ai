<template>
    <div class="goods-classify-container">
        <div class="page-header">
            <div class="header-left">
                <h3>商品分类管理</h3>
                <span class="header-desc">管理商品分类层级结构</span>
            </div>
            <div class="header-actions">
                <button class="refresh-btn" @click="forceRefresh" :disabled="loading">
                    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                        <path d="M23 4v6h-6M1 20v-6h6"/>
                        <path d="M3.51 9a9 9 0 0 1 14.85-3.36L23 10M1 14l4.64 4.36A9 9 0 0 0 20.49 15"/>
                    </svg>
                    <span>刷新</span>
                </button>
                <button class="add-btn" @click="handleAddRoot" v-if="canWrite">
                    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                        <line x1="12" y1="5" x2="12" y2="19"/>
                        <line x1="5" y1="12" x2="19" y2="12"/>
                    </svg>
                    <span>添加一级分类</span>
                </button>
            </div>
        </div>

        <div class="classify-toolbar">
            <div class="toolbar-left">
                <div class="view-switch">
                    <button 
                        class="view-btn" 
                        :class="{ active: viewMode === 'tree' }" 
                        @click="viewMode = 'tree'"
                        title="树形视图"
                    >
                        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                            <path d="M12 3v18M3 12h18M8 8l4-4 4 4M8 16l4 4 4-4"/>
                        </svg>
                    </button>
                    <button 
                        class="view-btn" 
                        :class="{ active: viewMode === 'list' }" 
                        @click="viewMode = 'list'"
                        title="列表视图"
                    >
                        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                            <line x1="8" y1="6" x2="21" y2="6"/>
                            <line x1="8" y1="12" x2="21" y2="12"/>
                            <line x1="8" y1="18" x2="21" y2="18"/>
                            <circle cx="4" cy="6" r="1.5" fill="currentColor"/>
                            <circle cx="4" cy="12" r="1.5" fill="currentColor"/>
                            <circle cx="4" cy="18" r="1.5" fill="currentColor"/>
                        </svg>
                    </button>
                </div>
                <div class="expand-actions">
                    <button class="action-link" @click="expandAll">全部展开</button>
                    <span class="divider">|</span>
                    <button class="action-link" @click="collapseAll">全部折叠</button>
                </div>
            </div>
            <div class="toolbar-right">
                <div class="search-box">
                    <svg class="search-icon" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                        <circle cx="11" cy="11" r="8"/>
                        <path d="M21 21l-4.35-4.35"/>
                    </svg>
                    <input 
                        type="text" 
                        v-model="searchKeyword" 
                        placeholder="搜索分类名称..." 
                        class="search-input"
                        @input="handleSearch"
                    >
                    <button v-if="searchKeyword" class="clear-btn" @click="clearSearch">
                        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                            <line x1="18" y1="6" x2="6" y2="18"/>
                            <line x1="6" y1="6" x2="18" y2="18"/>
                        </svg>
                    </button>
                </div>
            </div>
        </div>

        <div class="classify-content" ref="scrollContainer">
            <div class="loading-overlay" v-if="loading">
                <div class="loading-spinner">
                    <div class="spinner"></div>
                    <span>{{ isRetrying ? `重试中 (${retryCount}/${maxRetries})...` : '加载中...' }}</span>
                </div>
            </div>

            <div class="classify-tree-wrapper">
                <div v-if="filteredClassifyList.length === 0 && !loading" class="empty-wrapper">
                    <div class="empty-icon">
                        <svg width="64" height="64" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">
                            <path d="M22 19a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h5l2 3h9a2 2 0 0 1 2 2z"/>
                            <line x1="12" y1="11" x2="12" y2="17"/>
                            <line x1="9" y1="14" x2="15" y2="14"/>
                        </svg>
                    </div>
                    <p class="empty-text">{{ searchKeyword ? '未找到匹配的分类' : '暂无分类数据' }}</p>
                    <button v-if="!searchKeyword && canWrite" class="empty-add-btn" @click="handleAddRoot">
                        添加第一个分类
                    </button>
                </div>

                <div v-show="filteredClassifyList.length > 0" class="classify-tree" :class="{ 'list-mode': viewMode === 'list' }">
                    <ClassifyItem
                        v-for="item in filteredClassifyList"
                        :key="item.id"
                        :item="item"
                        :level="1"
                        :expanded-ids="expandedIds"
                        :can-write="canWrite"
                        :search-keyword="searchKeyword"
                        :loading-children="loadingChildren"
                        :load-children-error="loadChildrenError"
                        @toggle="toggleExpand"
                        @add="handleAddChild"
                        @edit="handleEdit"
                        @delete="handleDelete"
                        @delete-attribute="handleDeleteAttribute"
                        @add-attribute="handleAddAttribute"
                        @edit-attribute="handleEditAttribute"
                        @retry-load-children="handleRetryLoadChildren"
                    />
                </div>
            </div>
        </div>

        <Transition name="modal">
            <div v-if="showModal" class="modal-overlay" @click.self="closeModal">
                <div class="modal-content">
                    <div class="modal-header">
                        <h3>{{ modalTitle }}</h3>
                        <button class="modal-close" @click="closeModal">
                            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                                <line x1="18" y1="6" x2="6" y2="18"/>
                                <line x1="6" y1="6" x2="18" y2="18"/>
                            </svg>
                        </button>
                    </div>
                    <div class="modal-body">
                        <div class="form-group">
                            <label class="form-label">
                                分类名称 <span class="required">*</span>
                            </label>
                            <input 
                                type="text" 
                                v-model="formData.name" 
                                placeholder="请输入分类名称"
                                class="form-input"
                                :class="{ 'input-error': formErrors.name }"
                                maxlength="50"
                                @input="validateForm('name')"
                                @blur="validateForm('name')"
                            >
                            <span v-if="formErrors.name" class="error-message">{{ formErrors.name }}</span>
                        </div>
                        <div class="form-group">
                            <label class="form-label">分类层级</label>
                            <div class="level-display">
                                <span class="level-badge" :class="'level-' + formData.level">
                                    {{ getLevelName(formData.level) }}
                                </span>
                                <span v-if="formData.parentName" class="parent-info">
                                    父分类：{{ formData.parentName }}
                                </span>
                            </div>
                        </div>
                        <div class="form-tips" v-if="formData.level < 3">
                            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                                <circle cx="12" cy="12" r="10"/>
                                <path d="M12 16v-4M12 8h.01"/>
                            </svg>
                            <span>添加后可在该分类下创建{{ getLevelName(formData.level + 1) }}</span>
                        </div>
                    </div>
                    <div class="modal-footer">
                        <button class="btn-cancel" @click="closeModal">取消</button>
                        <button class="btn-confirm" @click="submitForm" :disabled="submitLoading">
                            {{ submitLoading ? '提交中...' : '确定' }}
                        </button>
                    </div>
                </div>
            </div>
        </Transition>

        <Transition name="confirm">
            <div v-if="showConfirm" class="confirm-overlay" @click.self="cancelConfirm">
                <div class="confirm-modal">
                    <div class="confirm-icon-wrapper danger">
                        <div class="confirm-icon">
                            <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                                <circle cx="12" cy="12" r="10"/>
                                <path d="M12 8v4M12 16h.01"/>
                            </svg>
                        </div>
                    </div>
                    <h3 class="confirm-title">确认删除</h3>
                    <p class="confirm-message">{{ confirmMessage }}</p>
                    <div class="confirm-buttons">
                        <button class="confirm-btn cancel" @click="cancelConfirm">取消</button>
                        <button class="confirm-btn danger" @click="confirmDelete" :disabled="deleteLoading">
                            {{ deleteLoading ? '删除中...' : '确认删除' }}
                        </button>
                    </div>
                </div>
            </div>
        </Transition>

        <Transition name="confirm">
            <div v-if="showAttributeConfirm" class="confirm-overlay" @click.self="cancelAttributeConfirm">
                <div class="confirm-modal attribute-confirm-modal">
                    <div class="confirm-icon-wrapper warning">
                        <div class="confirm-icon warning-icon">
                            <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                                <circle cx="12" cy="12" r="10"/>
                                <path d="M12 8v4M12 16h.01"/>
                            </svg>
                        </div>
                    </div>
                    <h3 class="confirm-title">确认删除属性</h3>
                    <p class="confirm-message">确定要删除属性"{{ attributeDeleteTarget?.attributeName }}"吗？此操作不可撤销。</p>
                    <div class="confirm-buttons">
                        <button class="confirm-btn cancel" @click="cancelAttributeConfirm">取消</button>
                        <button class="confirm-btn danger" @click="confirmDeleteAttribute" :disabled="attributeDeleteLoading">
                            {{ attributeDeleteLoading ? '删除中...' : '确认删除' }}
                        </button>
                    </div>
                </div>
            </div>
        </Transition>

        <Transition name="modal">
            <div v-if="showAttributeModal" class="modal-overlay" @click.self="closeAttributeModal">
                <div class="modal-content attribute-modal">
                    <div class="modal-header">
                        <h3>添加属性</h3>
                        <button class="modal-close" @click="closeAttributeModal">
                            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                                <line x1="18" y1="6" x2="6" y2="18"/>
                                <line x1="6" y1="6" x2="18" y2="18"/>
                            </svg>
                        </button>
                    </div>
                    <div class="modal-body">
                        <div class="form-group">
                            <label class="form-label">
                                所属分类
                            </label>
                            <div class="classify-info">
                                <span class="classify-name">{{ attributeFormData.classifyName }}</span>
                            </div>
                        </div>
                        <div class="form-group">
                            <label class="form-label">
                                属性名称 <span class="required">*</span>
                            </label>
                            <input 
                                type="text" 
                                v-model="attributeFormData.name" 
                                placeholder="请输入属性名称"
                                class="form-input"
                                :class="{ 'input-error': attributeFormErrors.name }"
                                maxlength="50"
                                @input="validateAttributeForm('name')"
                                @blur="validateAttributeForm('name')"
                            >
                            <span v-if="attributeFormErrors.name" class="error-message">{{ attributeFormErrors.name }}</span>
                        </div>
                        <div class="form-group">
                            <label class="form-label">
                                属性类型 <span class="required">*</span>
                            </label>
                            <div class="type-selector">
                                <button 
                                    v-for="type in attributeTypes" 
                                    :key="type.value"
                                    class="type-option"
                                    :class="{ active: attributeFormData._type === type.value }"
                                    @click="onAttributeTypeChange(type.value)"
                                >
                                    <span class="type-label">{{ type.label }}</span>
                                    <span class="type-desc">{{ type.desc }}</span>
                                </button>
                            </div>
                            <span v-if="attributeFormErrors._type" class="error-message">{{ attributeFormErrors._type }}</span>
                        </div>
                        <div class="form-group">
                            <label class="form-label">
                                属性值 <span class="required">*</span>
                            </label>
                            <!-- 动态类型：多值输入 -->
                            <template v-if="attributeFormData._type === 'dynamic'">
                                <div class="multi-value-input-container">
                                    <TransitionGroup name="value-tag" tag="div" class="value-tags-container">
                                        <span 
                                            v-for="(val, idx) in attributeFormData.values" 
                                            :key="`add-${idx}`"
                                            class="value-tag-item dynamic"
                                        >
                                            <span class="tag-value">{{ val }}</span>
                                            <button 
                                                type="button" 
                                                class="tag-remove-btn"
                                                @click="removeAttributeValue(idx)"
                                                title="移除"
                                            >
                                                <svg width="10" height="10" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3">
                                                    <line x1="18" y1="6" x2="6" y2="18"/>
                                                    <line x1="6" y1="6" x2="18" y2="18"/>
                                                </svg>
                                            </button>
                                        </span>
                                    </TransitionGroup>
                                    <div class="value-input-wrapper" :class="{ 'has-error': attributeFormErrors.values }">
                                        <input 
                                            type="text" 
                                            v-model="attributeFormNewValue" 
                                            placeholder="输入属性值后按回车添加"
                                            class="value-input"
                                            maxlength="100"
                                            @keydown.enter.prevent="addAttributeValue"
                                            @keydown.tab.prevent="addAttributeValue"
                                        >
                                        <button 
                                            type="button" 
                                            class="add-value-btn dynamic"
                                            @click="addAttributeValue"
                                            :disabled="!attributeFormNewValue.trim()"
                                            title="添加属性值"
                                        >
                                            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                                                <line x1="12" y1="5" x2="12" y2="19"/>
                                                <line x1="5" y1="12" x2="19" y2="12"/>
                                            </svg>
                                        </button>
                                    </div>
                                    <span v-if="attributeFormErrors.values" class="error-message">{{ attributeFormErrors.values }}</span>
                                    <div class="value-input-tips">
                                        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                                            <circle cx="12" cy="12" r="10"/>
                                            <path d="M12 16v-4M12 8h.01"/>
                                        </svg>
                                        <span>按回车或点击添加按钮添加属性值，支持多个可选值</span>
                                    </div>
                                </div>
                            </template>
                            <!-- 静态/输入类型：单值输入 -->
                            <template v-else>
                                <input 
                                    type="text" 
                                    v-model="attributeFormData.value" 
                                    :placeholder="attributeFormData._type === 'input' ? '请输入用户输入提示（如：请输入尺寸）' : '请输入属性值'"
                                    class="form-input"
                                    :class="{ 'input-error': attributeFormErrors.value }"
                                    maxlength="200"
                                    @input="validateAttributeForm('value')"
                                    @blur="validateAttributeForm('value')"
                                >
                                <span v-if="attributeFormErrors.value" class="error-message">{{ attributeFormErrors.value }}</span>
                                <div class="value-input-tips" v-if="attributeFormData._type === 'static'">
                                    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                                        <circle cx="12" cy="12" r="10"/>
                                        <path d="M12 16v-4M12 8h.01"/>
                                    </svg>
                                    <span>静态属性值为固定值，不可更改</span>
                                </div>
                                <div class="value-input-tips" v-else-if="attributeFormData._type === 'input'">
                                    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                                        <circle cx="12" cy="12" r="10"/>
                                        <path d="M12 16v-4M12 8h.01"/>
                                    </svg>
                                    <span>用户在商品发布时自行输入该属性的值</span>
                                </div>
                            </template>
                        </div>
                    </div>
                    <div class="modal-footer">
                        <button class="btn-cancel" @click="closeAttributeModal">取消</button>
                        <button class="btn-confirm" @click="submitAttributeForm" :disabled="attributeSubmitLoading">
                            {{ attributeSubmitLoading ? '提交中...' : '确定' }}
                        </button>
                    </div>
                </div>
            </div>
        </Transition>

        <Transition name="modal">
            <div v-if="showEditAttributeModal" class="modal-overlay" @click.self="closeEditAttributeModal">
                <div class="modal-content attribute-modal">
                    <div class="modal-header">
                        <h3>编辑属性</h3>
                        <button class="modal-close" @click="closeEditAttributeModal">
                            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                                <line x1="18" y1="6" x2="6" y2="18"/>
                                <line x1="6" y1="6" x2="18" y2="18"/>
                            </svg>
                        </button>
                    </div>
                    <div class="modal-body">
                        <div class="form-group">
                            <label class="form-label">
                                所属分类
                            </label>
                            <div class="classify-info">
                                <span class="classify-name">{{ editAttributeFormData.classifyName }}</span>
                            </div>
                        </div>
                        <div class="form-group">
                            <label class="form-label">
                                属性名称 <span class="required">*</span>
                            </label>
                            <input 
                                type="text" 
                                v-model="editAttributeFormData.name" 
                                placeholder="请输入属性名称"
                                class="form-input"
                                :class="{ 'input-error': editAttributeFormErrors.name }"
                                maxlength="50"
                                @input="validateEditAttributeForm('name')"
                                @blur="validateEditAttributeForm('name')"
                            >
                            <span v-if="editAttributeFormErrors.name" class="error-message">{{ editAttributeFormErrors.name }}</span>
                        </div>
                        <div class="form-group">
                            <label class="form-label">
                                属性类型 <span class="required">*</span>
                            </label>
                            <div class="type-selector">
                                <button 
                                    v-for="type in attributeTypes" 
                                    :key="type.value"
                                    class="type-option"
                                    :class="{ active: editAttributeFormData._type === type.value }"
                                    @click="onEditAttributeTypeChange(type.value)"
                                >
                                    <span class="type-label">{{ type.label }}</span>
                                    <span class="type-desc">{{ type.desc }}</span>
                                </button>
                            </div>
                            <span v-if="editAttributeFormErrors._type" class="error-message">{{ editAttributeFormErrors._type }}</span>
                        </div>
                        <div class="form-group">
                            <label class="form-label">
                                属性值 <span class="required">*</span>
                            </label>
                            <!-- 动态类型：多值输入 -->
                            <template v-if="editAttributeFormData._type === 'dynamic'">
                                <div class="multi-value-input-container">
                                    <TransitionGroup name="value-tag" tag="div" class="value-tags-container">
                                        <span 
                                            v-for="(val, idx) in editAttributeFormData.values" 
                                            :key="`edit-${idx}`"
                                            class="value-tag-item dynamic"
                                        >
                                            <span class="tag-value">{{ val }}</span>
                                            <button 
                                                type="button" 
                                                class="tag-remove-btn"
                                                @click="removeEditAttributeValue(idx)"
                                                title="移除"
                                            >
                                                <svg width="10" height="10" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3">
                                                    <line x1="18" y1="6" x2="6" y2="18"/>
                                                    <line x1="6" y1="6" x2="18" y2="18"/>
                                                </svg>
                                            </button>
                                        </span>
                                    </TransitionGroup>
                                    <div class="value-input-wrapper" :class="{ 'has-error': editAttributeFormErrors.values }">
                                        <input 
                                            type="text" 
                                            v-model="editAttributeFormNewValue" 
                                            placeholder="输入属性值后按回车添加"
                                            class="value-input"
                                            maxlength="100"
                                            @keydown.enter.prevent="addEditAttributeValue"
                                            @keydown.tab.prevent="addEditAttributeValue"
                                        >
                                        <button 
                                            type="button" 
                                            class="add-value-btn dynamic"
                                            @click="addEditAttributeValue"
                                            :disabled="!editAttributeFormNewValue.trim()"
                                            title="添加属性值"
                                        >
                                            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                                                <line x1="12" y1="5" x2="12" y2="19"/>
                                                <line x1="5" y1="12" x2="19" y2="12"/>
                                            </svg>
                                        </button>
                                    </div>
                                    <span v-if="editAttributeFormErrors.values" class="error-message">{{ editAttributeFormErrors.values }}</span>
                                    <div class="value-input-tips">
                                        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                                            <circle cx="12" cy="12" r="10"/>
                                            <path d="M12 16v-4M12 8h.01"/>
                                        </svg>
                                        <span>按回车或点击添加按钮添加属性值，支持多个可选值</span>
                                    </div>
                                </div>
                            </template>
                            <!-- 静态/输入类型：单值输入 -->
                            <template v-else>
                                <input 
                                    type="text" 
                                    v-model="editAttributeFormData.value" 
                                    :placeholder="editAttributeFormData._type === 'input' ? '请输入用户输入提示（如：请输入尺寸）' : '请输入属性值'"
                                    class="form-input"
                                    :class="{ 'input-error': editAttributeFormErrors.value }"
                                    maxlength="200"
                                    @input="validateEditAttributeForm('value')"
                                    @blur="validateEditAttributeForm('value')"
                                >
                                <span v-if="editAttributeFormErrors.value" class="error-message">{{ editAttributeFormErrors.value }}</span>
                                <div class="value-input-tips" v-if="editAttributeFormData._type === 'static'">
                                    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                                        <circle cx="12" cy="12" r="10"/>
                                        <path d="M12 16v-4M12 8h.01"/>
                                    </svg>
                                    <span>静态属性值为固定值，不可更改</span>
                                </div>
                                <div class="value-input-tips" v-else-if="editAttributeFormData._type === 'input'">
                                    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                                        <circle cx="12" cy="12" r="10"/>
                                        <path d="M12 16v-4M12 8h.01"/>
                                    </svg>
                                    <span>用户在商品发布时自行输入该属性的值</span>
                                </div>
                            </template>
                        </div>
                    </div>
                    <div class="modal-footer">
                        <button class="btn-cancel" @click="closeEditAttributeModal">取消</button>
                        <button class="btn-confirm" @click="submitEditAttributeForm" :disabled="editAttributeSubmitLoading">
                            {{ editAttributeSubmitLoading ? '提交中...' : '确定' }}
                        </button>
                    </div>
                </div>
            </div>
        </Transition>

        <Transition name="toast">
            <div v-if="showToast" class="custom-toast" :class="toastType">
                <div class="toast-icon">
                    <div v-if="toastType === 'success'" class="icon-success">
                        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3">
                            <path d="M5 13l4 4L19 7"/>
                        </svg>
                    </div>
                    <div v-else-if="toastType === 'error'" class="icon-error">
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
                    <div class="toast-title">{{ toastTitle }}</div>
                    <div class="toast-message">{{ toastMessage }}</div>
                </div>
                <button class="toast-close" @click="hideToast">
                    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                        <line x1="18" y1="6" x2="6" y2="18"/>
                        <line x1="6" y1="6" x2="18" y2="18"/>
                    </svg>
                </button>
                <div class="toast-progress-container">
                    <div 
                        class="toast-progress-bar" 
                        :class="'progress-' + toastType"
                        :style="{ animationDuration: toastDuration + 'ms' }"
                        :key="toastKey"
                    ></div>
                </div>
            </div>
        </Transition>
    </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted, nextTick, watch } from 'vue'
import { useStore } from 'vuex'
import { onBeforeRouteLeave } from 'vue-router'
import { getGoodsClassifyList, getGoodsClassifyChildren, addGoodsClassify, updateGoodsClassify, deleteGoodsClassify, deleteAttribute, addAttribute, updateAttribute } from '../api/index'
import ClassifyItem from '../components/ClassifyItem.vue'

const store = useStore()

const canWrite = computed(() => store.getters.canWrite)

const classifyList = ref([])
const loading = ref(false)
const searchKeyword = ref('')
const viewMode = ref('tree')
const expandedIds = ref([])

const showModal = ref(false)
const modalTitle = ref('添加分类')
const formData = ref({
    id: null,
    name: '',
    level: 1,
    pid: null,
    parentName: ''
})
const formErrors = ref({
    name: ''
})
const submitLoading = ref(false)

const showConfirm = ref(false)
const confirmMessage = ref('')
const deleteTarget = ref(null)
const deleteLoading = ref(false)

const showAttributeConfirm = ref(false)
const attributeDeleteTarget = ref(null)
const attributeDeleteLoading = ref(false)

const showAttributeModal = ref(false)
const attributeFormData = ref({
    classifyId: null,
    classifyName: '',
    name: '',
    value: '',
    values: [],
    _type: 'static'
})
const attributeFormErrors = ref({
    name: '',
    value: '',
    values: '',
    _type: ''
})
const attributeSubmitLoading = ref(false)
const attributeFormNewValue = ref('')
const attributeTypes = [
    { value: 'static', label: '静态', desc: '固定值' },
    { value: 'dynamic', label: '动态', desc: '可选值' },
    { value: 'input', label: '输入', desc: '用户输入' }
]

const showEditAttributeModal = ref(false)
const editAttributeFormData = ref({
    classifyId: null,
    classifyName: '',
    attributeId: null,
    name: '',
    value: '',
    values: [],
    _type: 'static'
})
const editAttributeFormErrors = ref({
    name: '',
    value: '',
    values: '',
    _type: ''
})
const editAttributeSubmitLoading = ref(false)
const editAttributeFormNewValue = ref('')

const showToast = ref(false)
const toastType = ref('success')
const toastTitle = ref('')
const toastMessage = ref('')
const toastDuration = ref(3000)
const toastKey = ref(0)
let toastTimer = null

const scrollContainer = ref(null)
const PAGE_KEY = 'goods-classify'
const USER_KEY = 'goods-classify-user'
const savedScrollPosition = ref(0)
const savedPageState = ref(null)

const retryCount = ref(0)
const maxRetries = 3
const isRetrying = ref(false)

const loadingChildren = ref({})
const loadChildrenError = ref({})

const dataLoaded = ref(false)
let fetchPromise = null

const filteredClassifyList = computed(() => {
    if (!searchKeyword.value) {
        return classifyList.value
    }
    return filterByKeyword(classifyList.value, searchKeyword.value.toLowerCase())
})

const filterByKeyword = (list, keyword) => {
    const result = []
    for (const item of list) {
        const nameMatch = item.name.toLowerCase().includes(keyword)
        const hasChildren = item.has_children || (item.children && item.children.length > 0)
        
        if (nameMatch) {
            result.push(item)
        } else if (hasChildren && item.children && item.children.length > 0) {
            const filteredChildren = filterByKeyword(item.children, keyword)
            if (filteredChildren.length > 0) {
                result.push({
                    ...item,
                    children: filteredChildren
                })
            }
        }
    }
    return result
}

/**
 * 获取分类列表
 * @param {boolean} preserveScroll - 是否保持滚动位置
 * @param {boolean} forceReload - 是否强制重新加载（忽略缓存）
 * @returns {Promise} - 返回请求Promise
 */
const fetchClassifyList = async (preserveScroll = false, forceReload = false) => {
    if (fetchPromise) {
        return fetchPromise
    }
    
    if (dataLoaded.value && !forceReload) {
        return
    }
    
    if (preserveScroll) {
        saveScrollPosition()
    }
    
    loading.value = true
    retryCount.value = 0
    isRetrying.value = false
    
    fetchPromise = (async () => {
        try {
            const res = await getGoodsClassifyList({ lazy: 1 })
            console.log('API响应数据:', res)
            let list = null
            if (res && res.classify_list) {
                list = res.classify_list
            } else if (res && res.data && res.data.classify_list) {
                list = res.data.classify_list
            } else if (Array.isArray(res)) {
                list = res
            } else if (res && res.data && Array.isArray(res.data)) {
                list = res.data
            }
            if (list && Array.isArray(list)) {
                classifyList.value = list.map(item => ({
                    ...item,
                    children: [],
                    childrenLoaded: false
                }))
                dataLoaded.value = true
            } else {
                console.warn('未获取到有效的分类数据:', res)
                classifyList.value = []
            }
        } catch (error) {
            console.error('获取分类列表失败:', error)
            if (retryCount.value < maxRetries) {
                isRetrying.value = true
                showToastMessage('warning', '请求失败', `正在重试...`)
                retryCount.value++
                await new Promise(resolve => setTimeout(resolve, 1000 * retryCount.value))
                fetchPromise = null
                return fetchClassifyList(preserveScroll, forceReload)
            }
            showToastMessage('error', '获取失败', '无法加载分类数据，请稍后重试')
            classifyList.value = []
        } finally {
            loading.value = false
            isRetrying.value = false
            fetchPromise = null
            
            if (preserveScroll) {
                await nextTick()
                if (expandedIds.value.length > 0) {
                    await loadChildrenForExpandedItems()
                }
                restoreScrollPosition()
            }
        }
    })()
    
    return fetchPromise
}

/**
 * 强制刷新分类列表
 * @returns {Promise} - 返回请求Promise
 */
const forceRefresh = async () => {
    dataLoaded.value = false
    return fetchClassifyList(true, true)
}

const initExpandedIds = (list) => {
    const ids = []
    const collectIds = (items) => {
        for (const item of items) {
            if (item.children && item.children.length > 0) {
                ids.push(item.id)
                collectIds(item.children)
            }
        }
    }
    collectIds(list)
    expandedIds.value = ids
}

/**
 * 懒加载子分类数据
 * @param {number} parentId - 父分类ID
 * @param {Object} item - 分类项对象
 */
const loadChildren = async (parentId, item) => {
    if (item.childrenLoaded || loadingChildren.value[parentId]) {
        return
    }
    
    loadingChildren.value[parentId] = true
    loadChildrenError.value[parentId] = null
    
    try {
        const res = await getGoodsClassifyChildren(parentId, { level: 3 })
        let children = null
        
        if (res && res.classify_list) {
            children = res.classify_list
        } else if (res && res.data && res.data.classify_list) {
            children = res.data.classify_list
        } else if (Array.isArray(res)) {
            children = res
        }
        
        if (children && Array.isArray(children)) {
            item.children = children.map(child => ({
                ...child,
                children: child.children || [],
                childrenLoaded: child.has_children === false
            }))
            item.childrenLoaded = true
        }
    } catch (error) {
        console.error('加载子分类失败:', error)
        loadChildrenError.value[parentId] = error.message || '加载失败'
        showToastMessage('error', '加载失败', '无法加载子分类数据，请重试')
    } finally {
        loadingChildren.value[parentId] = false
    }
}

/**
 * 重试加载子分类
 * @param {number} parentId - 父分类ID
 * @param {Object} item - 分类项对象
 */
const retryLoadChildren = async (parentId, item) => {
    loadChildrenError.value[parentId] = null
    await loadChildren(parentId, item)
}

/**
 * 处理重试加载子分类事件
 * @param {Object} data - 包含parentId和item的对象
 */
const handleRetryLoadChildren = async (data) => {
    await retryLoadChildren(data.parentId, data.item)
}

const toggleExpand = async (id) => {
    const index = expandedIds.value.indexOf(id)
    if (index > -1) {
        expandedIds.value.splice(index, 1)
    } else {
        expandedIds.value.push(id)
        const item = findItemById(classifyList.value, id)
        if (item && item.has_children && !item.childrenLoaded) {
            await loadChildren(id, item)
        }
    }
}

/**
 * 根据ID查找分类项
 * @param {Array} list - 分类列表
 * @param {number} id - 分类ID
 * @returns {Object|null} - 找到的分类项或null
 */
const findItemById = (list, id) => {
    for (const item of list) {
        if (item.id === id) {
            return item
        }
        if (item.children && item.children.length > 0) {
            const found = findItemById(item.children, id)
            if (found) return found
        }
    }
    return null
}

const expandAll = async () => {
    const ids = []
    const collectIds = async (items) => {
        for (const item of items) {
            if (item.has_children) {
                ids.push(item.id)
                if (!item.childrenLoaded) {
                    await loadChildren(item.id, item)
                }
                if (item.children && item.children.length > 0) {
                    await collectIds(item.children)
                }
            }
        }
    }
    await collectIds(classifyList.value)
    expandedIds.value = ids
}

const collapseAll = () => {
    expandedIds.value = []
}

const handleSearch = () => {
    if (searchKeyword.value) {
        expandAll()
    }
}

const clearSearch = () => {
    searchKeyword.value = ''
}

const getLevelName = (level) => {
    const names = { 1: '一级分类', 2: '二级分类', 3: '三级分类' }
    return names[level] || `${level}级分类`
}

const handleAddRoot = () => {
    modalTitle.value = '添加一级分类'
    formData.value = {
        id: null,
        name: '',
        level: 1,
        pid: null,
        parentName: ''
    }
    formErrors.value = { name: '' }
    showModal.value = true
}

const handleAddChild = (parent) => {
    if (parent.level >= 3) {
        showToastMessage('warning', '无法添加', '三级分类下不能再添加子分类')
        return
    }
    modalTitle.value = `添加${getLevelName(parent.level + 1)}`
    formData.value = {
        id: null,
        name: '',
        level: parent.level + 1,
        pid: parent.id,
        parentName: parent.name
    }
    formErrors.value = { name: '' }
    showModal.value = true
}

const handleEdit = (item) => {
    modalTitle.value = '编辑分类'
    formData.value = {
        id: item.id,
        name: item.name,
        level: item.level,
        pid: item.pid,
        parentName: item.parentName || ''
    }
    formErrors.value = { name: '' }
    showModal.value = true
}

const handleDelete = (item) => {
    deleteTarget.value = item
    const hasChildren = item.has_children || (item.children && item.children.length > 0)
    if (hasChildren) {
        const childrenCount = item.children_count || countAllChildren(item)
        confirmMessage.value = `确定要删除分类"${item.name}"吗？该分类下有${childrenCount}个子分类，删除后将一并删除。`
    } else {
        confirmMessage.value = `确定要删除分类"${item.name}"吗？此操作不可撤销。`
    }
    showConfirm.value = true
}

const countAllChildren = (item) => {
    let count = 0
    if (item.children_count !== undefined) {
        return item.children_count
    }
    if (item.children) {
        count = item.children.length
        for (const child of item.children) {
            count += countAllChildren(child)
        }
    }
    return count
}

const validateForm = (field) => {
    if (field === 'name' || !field) {
        formErrors.value.name = ''
        const name = formData.value.name.trim()
        if (!name) {
            formErrors.value.name = '分类名称不能为空'
            return false
        }
        if (name.length < 2) {
            formErrors.value.name = '分类名称至少2个字符'
            return false
        }
        if (name.length > 50) {
            formErrors.value.name = '分类名称最多50个字符'
            return false
        }
    }
    return true
}

const submitForm = async () => {
    if (!validateForm()) {
        return
    }
    
    submitLoading.value = true
    saveScrollPosition()
    
    try {
        if (formData.value.id) {
            const res = await updateGoodsClassify(formData.value.id, {
                name: formData.value.name.trim()
            })
            if (res.status === 200 || res.status === 201) {
                showToastMessage('success', '更新成功', '分类信息已更新')
                closeModal()
                await fetchClassifyList(true, true)
            } else {
                showToastMessage('error', '更新失败', res.message || '请稍后重试')
            }
        } else {
            const res = await addGoodsClassify({
                name: formData.value.name.trim(),
                level: formData.value.level,
                pid: formData.value.pid
            })
            if (res.status === 200 || res.status === 201) {
                showToastMessage('success', '添加成功', '新分类已创建')
                closeModal()
                await fetchClassifyList(true, true)
            } else {
                showToastMessage('error', '添加失败', res.message || '请稍后重试')
            }
        }
    } catch (error) {
        console.error('提交失败:', error)
        showToastMessage('error', '操作失败', error.message || '请稍后重试')
    } finally {
        submitLoading.value = false
    }
}

const closeModal = () => {
    showModal.value = false
    formData.value = {
        id: null,
        name: '',
        level: 1,
        pid: null,
        parentName: ''
    }
    formErrors.value = { name: '' }
}

const cancelConfirm = () => {
    showConfirm.value = false
    deleteTarget.value = null
}

const confirmDelete = async () => {
    if (!deleteTarget.value) return
    
    deleteLoading.value = true
    saveScrollPosition()
    
    try {
        const res = await deleteGoodsClassify(deleteTarget.value.id)
        if (res.status === 200 || res.status === 201) {
            showToastMessage('success', '删除成功', '分类已删除')
            showConfirm.value = false
            deleteTarget.value = null
            await fetchClassifyList(true, true)
        } else {
            showToastMessage('error', '删除失败', res.message || '请稍后重试')
        }
    } catch (error) {
        console.error('删除失败:', error)
        showToastMessage('error', '删除失败', error.message || '请稍后重试')
    } finally {
        deleteLoading.value = false
    }
}

/**
 * 处理删除属性事件
 * @param {Object} data - 包含classifyId, attributeId, attributeName的对象
 */
const handleDeleteAttribute = (data) => {
    attributeDeleteTarget.value = data
    showAttributeConfirm.value = true
}

/**
 * 取消属性删除确认
 */
const cancelAttributeConfirm = () => {
    showAttributeConfirm.value = false
    attributeDeleteTarget.value = null
}

/**
 * 确认删除属性
 */
const confirmDeleteAttribute = async () => {
    if (!attributeDeleteTarget.value) return
    
    attributeDeleteLoading.value = true
    saveScrollPosition()
    
    try {
        const { classifyId, attributeId } = attributeDeleteTarget.value
        const res = await deleteAttribute(classifyId, attributeId)
        if (res.status === 200 || res.status === 201) {
            showToastMessage('success', '删除成功', '属性已删除')
            showAttributeConfirm.value = false
            attributeDeleteTarget.value = null
            await fetchClassifyList(true, true)
        } else {
            showToastMessage('error', '删除失败', res.message || '请稍后重试')
        }
    } catch (error) {
        console.error('删除属性失败:', error)
        showToastMessage('error', '删除失败', error.message || '请稍后重试')
    } finally {
        attributeDeleteLoading.value = false
    }
}

/**
 * 处理添加属性事件
 * @param {Object} data - 包含classifyId和classifyName的对象
 */
const handleAddAttribute = (data) => {
    attributeFormData.value = {
        classifyId: data.classifyId,
        classifyName: data.classifyName,
        name: '',
        value: '',
        values: [],
        _type: 'static'
    }
    attributeFormErrors.value = {
        name: '',
        value: '',
        values: '',
        _type: ''
    }
    attributeFormNewValue.value = ''
    showAttributeModal.value = true
}

/**
 * 关闭添加属性弹窗
 */
const closeAttributeModal = () => {
    showAttributeModal.value = false
    attributeFormData.value = {
        classifyId: null,
        classifyName: '',
        name: '',
        value: '',
        values: [],
        _type: 'static'
    }
    attributeFormErrors.value = {
        name: '',
        value: '',
        values: '',
        _type: ''
    }
    attributeFormNewValue.value = ''
}

/**
 * 处理属性类型变更（添加弹窗）
 * @param {string} newType - 新类型
 */
const onAttributeTypeChange = (newType) => {
    const oldType = attributeFormData.value._type
    attributeFormData.value._type = newType
    
    if (oldType !== newType) {
        if (newType === 'dynamic') {
            if (attributeFormData.value.value && attributeFormData.value.value.trim()) {
                attributeFormData.value.values = [attributeFormData.value.value.trim()]
            }
            attributeFormData.value.value = ''
        } else {
            if (attributeFormData.value.values.length > 0) {
                attributeFormData.value.value = attributeFormData.value.values[0]
            }
            attributeFormData.value.values = []
        }
        attributeFormErrors.value.value = ''
        attributeFormErrors.value.values = ''
    }
}

/**
 * 添加属性值（添加弹窗）
 */
const addAttributeValue = () => {
    const value = attributeFormNewValue.value.trim()
    if (!value) return
    
    if (attributeFormData.value.values.includes(value)) {
        showToastMessage('warning', '重复提示', '该属性值已存在')
        return
    }
    
    attributeFormData.value.values.push(value)
    attributeFormNewValue.value = ''
    attributeFormErrors.value.values = ''
}

/**
 * 移除属性值（添加弹窗）
 * @param {number} index - 值索引
 */
const removeAttributeValue = (index) => {
    attributeFormData.value.values.splice(index, 1)
}

/**
 * 验证属性表单
 * @param {string} field - 字段名
 */
const validateAttributeForm = (field) => {
    if (field === 'name' || !field) {
        attributeFormErrors.value.name = ''
        const name = attributeFormData.value.name.trim()
        if (!name) {
            attributeFormErrors.value.name = '属性名称不能为空'
        } else if (name.length < 1) {
            attributeFormErrors.value.name = '属性名称至少1个字符'
        } else if (name.length > 50) {
            attributeFormErrors.value.name = '属性名称最多50个字符'
        }
    }
    
    if (attributeFormData.value._type === 'dynamic') {
        if (field === 'values' || !field) {
            attributeFormErrors.value.values = ''
            if (attributeFormData.value.values.length === 0) {
                attributeFormErrors.value.values = '请至少添加一个属性值'
            }
        }
    } else {
        if (field === 'value' || !field) {
            attributeFormErrors.value.value = ''
            const value = attributeFormData.value.value.trim()
            if (!value) {
                attributeFormErrors.value.value = '属性值不能为空'
            } else if (value.length > 200) {
                attributeFormErrors.value.value = '属性值最多200个字符'
            }
        }
    }
    
    if (field === '_type' || !field) {
        attributeFormErrors.value._type = ''
        if (!attributeFormData.value._type) {
            attributeFormErrors.value._type = '请选择属性类型'
        }
    }
    
    const hasError = attributeFormErrors.value.name || 
                     attributeFormErrors.value._type ||
                     (attributeFormData.value._type === 'dynamic' ? attributeFormErrors.value.values : attributeFormErrors.value.value)
    return !hasError
}

/**
 * 提交属性表单
 */
const submitAttributeForm = async () => {
    if (!validateAttributeForm()) {
        return
    }
    
    attributeSubmitLoading.value = true
    
    try {
        const { classifyId, name, value, values, _type } = attributeFormData.value
        const submitValue = _type === 'dynamic' ? values.join(',') : value.trim()
        
        const res = await addAttribute(classifyId, {
            name: name.trim(),
            value: submitValue,
            _type
        })
        
        if (res.status === 200 || res.status === 201) {
            showToastMessage('success', '添加成功', '属性已添加')
            closeAttributeModal()
            await fetchClassifyList(true, true)
        } else {
            showToastMessage('error', '添加失败', res.message || '请稍后重试')
        }
    } catch (error) {
        console.error('添加属性失败:', error)
        showToastMessage('error', '添加失败', error.message || '请稍后重试')
    } finally {
        attributeSubmitLoading.value = false
    }
}

/**
 * 解析属性值为数组
 * @param {string} value - 属性值字符串
 * @returns {Array<string>} 属性值数组
 */
const parseAttributeValues = (value) => {
    if (!value) return []
    if (typeof value === 'string') {
        return value.split(',').map(v => v.trim()).filter(v => v.length > 0)
    }
    if (Array.isArray(value)) {
        return value.filter(v => v && v.trim().length > 0)
    }
    return []
}

/**
 * 处理编辑属性事件
 * @param {Object} data - 包含classifyId, classifyName, attributeId等信息的对象
 */
const handleEditAttribute = (data) => {
    const isDynamic = data.attributeType === 'dynamic'
    editAttributeFormData.value = {
        classifyId: data.classifyId,
        classifyName: data.classifyName,
        attributeId: data.attributeId,
        name: data.attributeName,
        value: isDynamic ? '' : (data.attributeValue || ''),
        values: isDynamic ? parseAttributeValues(data.attributeValue) : [],
        _type: data.attributeType
    }
    editAttributeFormErrors.value = {
        name: '',
        value: '',
        values: '',
        _type: ''
    }
    editAttributeFormNewValue.value = ''
    showEditAttributeModal.value = true
}

/**
 * 关闭编辑属性弹窗
 */
const closeEditAttributeModal = () => {
    showEditAttributeModal.value = false
    editAttributeFormData.value = {
        classifyId: null,
        classifyName: '',
        attributeId: null,
        name: '',
        value: '',
        values: [],
        _type: 'static'
    }
    editAttributeFormErrors.value = {
        name: '',
        value: '',
        values: '',
        _type: ''
    }
    editAttributeFormNewValue.value = ''
}

/**
 * 处理属性类型变更（编辑弹窗）
 * @param {string} newType - 新类型
 */
const onEditAttributeTypeChange = (newType) => {
    const oldType = editAttributeFormData.value._type
    editAttributeFormData.value._type = newType
    
    if (oldType !== newType) {
        if (newType === 'dynamic') {
            if (editAttributeFormData.value.value && editAttributeFormData.value.value.trim()) {
                editAttributeFormData.value.values = [editAttributeFormData.value.value.trim()]
            }
            editAttributeFormData.value.value = ''
        } else {
            if (editAttributeFormData.value.values.length > 0) {
                editAttributeFormData.value.value = editAttributeFormData.value.values[0]
            }
            editAttributeFormData.value.values = []
        }
        editAttributeFormErrors.value.value = ''
        editAttributeFormErrors.value.values = ''
    }
}

/**
 * 添加属性值（编辑弹窗）
 */
const addEditAttributeValue = () => {
    const value = editAttributeFormNewValue.value.trim()
    if (!value) return
    
    if (editAttributeFormData.value.values.includes(value)) {
        showToastMessage('warning', '重复提示', '该属性值已存在')
        return
    }
    
    editAttributeFormData.value.values.push(value)
    editAttributeFormNewValue.value = ''
    editAttributeFormErrors.value.values = ''
}

/**
 * 移除属性值（编辑弹窗）
 * @param {number} index - 值索引
 */
const removeEditAttributeValue = (index) => {
    editAttributeFormData.value.values.splice(index, 1)
}

/**
 * 验证编辑属性表单
 * @param {string} field - 字段名
 */
const validateEditAttributeForm = (field) => {
    if (field === 'name' || !field) {
        editAttributeFormErrors.value.name = ''
        const name = editAttributeFormData.value.name.trim()
        if (!name) {
            editAttributeFormErrors.value.name = '属性名称不能为空'
        } else if (name.length < 1) {
            editAttributeFormErrors.value.name = '属性名称至少1个字符'
        } else if (name.length > 50) {
            editAttributeFormErrors.value.name = '属性名称最多50个字符'
        }
    }
    
    if (editAttributeFormData.value._type === 'dynamic') {
        if (field === 'values' || !field) {
            editAttributeFormErrors.value.values = ''
            if (editAttributeFormData.value.values.length === 0) {
                editAttributeFormErrors.value.values = '请至少添加一个属性值'
            }
        }
    } else {
        if (field === 'value' || !field) {
            editAttributeFormErrors.value.value = ''
            const value = editAttributeFormData.value.value.trim()
            if (!value) {
                editAttributeFormErrors.value.value = '属性值不能为空'
            } else if (value.length > 200) {
                editAttributeFormErrors.value.value = '属性值最多200个字符'
            }
        }
    }
    
    if (field === '_type' || !field) {
        editAttributeFormErrors.value._type = ''
        if (!editAttributeFormData.value._type) {
            editAttributeFormErrors.value._type = '请选择属性类型'
        }
    }
    
    const hasError = editAttributeFormErrors.value.name || 
                     editAttributeFormErrors.value._type ||
                     (editAttributeFormData.value._type === 'dynamic' ? editAttributeFormErrors.value.values : editAttributeFormErrors.value.value)
    return !hasError
}

/**
 * 提交编辑属性表单
 */
const submitEditAttributeForm = async () => {
    if (!validateEditAttributeForm()) {
        return
    }
    
    editAttributeSubmitLoading.value = true
    saveScrollPosition()
    
    try {
        const { classifyId, attributeId, name, value, values, _type } = editAttributeFormData.value
        const submitValue = _type === 'dynamic' ? values.join(',') : value.trim()
        
        const res = await updateAttribute(classifyId, attributeId, {
            name: name.trim(),
            value: submitValue,
            _type
        })
        
        if (res.status === 200 || res.status === 201) {
            showToastMessage('success', '更新成功', '属性已更新')
            closeEditAttributeModal()
            await fetchClassifyList(true, true)
        } else {
            showToastMessage('error', '更新失败', res.message || '请稍后重试')
        }
    } catch (error) {
        console.error('更新属性失败:', error)
        showToastMessage('error', '更新失败', error.message || '请稍后重试')
    } finally {
        editAttributeSubmitLoading.value = false
    }
}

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

const hideToast = () => {
    showToast.value = false
    if (toastTimer) {
        clearTimeout(toastTimer)
        toastTimer = null
    }
}

const saveScrollPosition = () => {
    const el = document.querySelector('.classify-content')
    if (el) {
        savedScrollPosition.value = el.scrollTop
        sessionStorage.setItem(`${PAGE_KEY}-scroll`, el.scrollTop.toString())
    }
}

const restoreScrollPosition = async () => {
    await nextTick()
    const saved = sessionStorage.getItem(`${PAGE_KEY}-scroll`)
    if (saved) {
        const el = document.querySelector('.classify-content')
        if (el) {
            el.scrollTop = parseFloat(saved)
        }
    }
}

const savePageState = () => {
    const currentUserId = store.state.user?.id || localStorage.getItem('user')
    const state = {
        searchKeyword: searchKeyword.value,
        viewMode: viewMode.value,
        expandedIds: expandedIds.value,
        timestamp: Date.now(),
        userId: currentUserId
    }
    sessionStorage.setItem(`${PAGE_KEY}-state`, JSON.stringify(state))
}

const restorePageState = () => {
    const saved = sessionStorage.getItem(`${PAGE_KEY}-state`)
    if (saved) {
        try {
            const state = JSON.parse(saved)
            const currentUserId = store.state.user?.id || (localStorage.getItem('user') ? JSON.parse(localStorage.getItem('user'))?.id : null)
            if (state.userId && state.userId !== currentUserId) {
                console.log('检测到用户变化，清除旧状态')
                clearPageState()
                return false
            }
            if (state.searchKeyword !== undefined) searchKeyword.value = state.searchKeyword
            if (state.viewMode !== undefined) viewMode.value = state.viewMode
            if (state.expandedIds !== undefined) expandedIds.value = state.expandedIds
            return true
        } catch (e) {
            console.warn('恢复页面状态失败:', e)
        }
    }
    return false
}

const clearPageState = () => {
    sessionStorage.removeItem(`${PAGE_KEY}-scroll`)
    sessionStorage.removeItem(`${PAGE_KEY}-state`)
    sessionStorage.removeItem(USER_KEY)
}

const fetchWithRetry = async (retryFn, maxRetry = maxRetries) => {
    retryCount.value = 0
    isRetrying.value = false
    
    while (retryCount.value <= maxRetry) {
        try {
            return await retryFn()
        } catch (error) {
            retryCount.value++
            if (retryCount.value > maxRetry) {
                throw error
            }
            isRetrying.value = true
            showToastMessage('warning', `请求失败`, `正在重试 (${retryCount.value}/${maxRetry})...`)
            await new Promise(resolve => setTimeout(resolve, 1000 * retryCount.value))
        }
    }
}

onBeforeRouteLeave((to, from, next) => {
    saveScrollPosition()
    savePageState()
    next()
})

onMounted(async () => {
    const hasState = restorePageState()
    await fetchClassifyList()
    
    if (hasState && expandedIds.value.length > 0) {
        await loadChildrenForExpandedItems()
        await restoreScrollPosition()
    }
})

/**
 * 为已展开的分类加载子分类数据
 */
const loadChildrenForExpandedItems = async () => {
    const loadRecursive = async (items) => {
        for (const item of items) {
            if (expandedIds.value.includes(item.id) && item.has_children && !item.childrenLoaded) {
                await loadChildren(item.id, item)
            }
            if (item.children && item.children.length > 0) {
                await loadRecursive(item.children)
            }
        }
    }
    
    await loadRecursive(classifyList.value)
}

onUnmounted(() => {
    if (toastTimer) {
        clearTimeout(toastTimer)
    }
})

watch([searchKeyword, viewMode, expandedIds], () => {
    savePageState()
}, { deep: true })
</script>

<style scoped>
.goods-classify-container {
    font-family: 'Microsoft YaHei', sans-serif;
    flex: 1;
    display: flex;
    flex-direction: column;
    background-color: #f5f7fa;
    overflow: hidden;
}

.page-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 20px 24px;
    background: linear-gradient(135deg, #fff 0%, #f8fafc 100%);
    border-bottom: 1px solid #e8ecf0;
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

.classify-toolbar {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 12px 24px;
    background: white;
    border-bottom: 1px solid #e8ecf0;
}

.toolbar-left {
    display: flex;
    align-items: center;
    gap: 20px;
}

.view-switch {
    display: flex;
    background: #f5f7fa;
    border-radius: 8px;
    padding: 4px;
}

.view-btn {
    padding: 8px 12px;
    background: transparent;
    border: none;
    border-radius: 6px;
    cursor: pointer;
    color: #8c8c8c;
    transition: all 0.2s ease;
}

.view-btn.active {
    background: white;
    color: #667eea;
    box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
}

.view-btn:hover:not(.active) {
    color: #595959;
}

.expand-actions {
    display: flex;
    align-items: center;
    gap: 8px;
}

.action-link {
    background: none;
    border: none;
    color: #667eea;
    font-size: 13px;
    cursor: pointer;
    padding: 4px 8px;
    border-radius: 4px;
    transition: all 0.2s ease;
}

.action-link:hover {
    background: #f0f2ff;
}

.divider {
    color: #d9d9d9;
}

.toolbar-right {
    display: flex;
    align-items: center;
}

.search-box {
    display: flex;
    align-items: center;
    background: #f5f7fa;
    border-radius: 8px;
    padding: 8px 14px;
    border: 1px solid transparent;
    transition: all 0.3s ease;
}

.search-box:focus-within {
    background: white;
    border-color: #667eea;
    box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
}

.search-icon {
    color: #8c8c8c;
    margin-right: 8px;
}

.search-input {
    border: none;
    background: transparent;
    outline: none;
    font-size: 14px;
    width: 200px;
    color: #1a1a2e;
}

.search-input::placeholder {
    color: #bfbfbf;
}

.clear-btn {
    background: none;
    border: none;
    padding: 4px;
    cursor: pointer;
    color: #8c8c8c;
    border-radius: 4px;
    display: flex;
    align-items: center;
    justify-content: center;
    transition: all 0.2s ease;
}

.clear-btn:hover {
    background: #e8e8e8;
    color: #595959;
}

.classify-content {
    flex: 1;
    overflow-y: auto;
    padding: 20px 24px;
    position: relative;
}

.classify-tree-wrapper {
    min-height: 100%;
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

.loading-wrapper {
    display: flex;
    justify-content: center;
    align-items: center;
    height: 300px;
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

.empty-wrapper {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    height: 300px;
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

.classify-tree {
    background: white;
    border-radius: 12px;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.04);
    overflow: hidden;
}

.classify-tree.list-mode {
    background: transparent;
}

.modal-overlay {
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
    z-index: 1000;
}

.modal-content {
    background: linear-gradient(180deg, #ffffff 0%, #fafbfc 100%);
    border-radius: 20px;
    width: 480px;
    max-width: 90%;
    box-shadow: 
        0 25px 50px -12px rgba(0, 0, 0, 0.25),
        0 0 0 1px rgba(255, 255, 255, 0.1) inset;
    overflow: hidden;
    transform-origin: center;
}

.modal-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 24px 28px;
    background: linear-gradient(135deg, rgba(102, 126, 234, 0.05) 0%, rgba(118, 75, 162, 0.05) 100%);
    border-bottom: 1px solid rgba(102, 126, 234, 0.1);
}

.modal-header h3 {
    font-size: 18px;
    font-weight: 600;
    color: #1a1a2e;
    margin: 0;
    display: flex;
    align-items: center;
    gap: 10px;
}

.modal-header h3::before {
    content: '';
    width: 4px;
    height: 20px;
    background: linear-gradient(180deg, #667eea 0%, #764ba2 100%);
    border-radius: 2px;
}

.modal-close {
    background: rgba(0, 0, 0, 0.04);
    border: none;
    padding: 8px;
    cursor: pointer;
    color: #8c8c8c;
    border-radius: 10px;
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    display: flex;
    align-items: center;
    justify-content: center;
}

.modal-close:hover {
    background: rgba(255, 107, 107, 0.1);
    color: #ff6b6b;
    transform: rotate(90deg);
}

.modal-body {
    padding: 28px;
}

.form-group {
    margin-bottom: 24px;
}

.form-group:last-child {
    margin-bottom: 0;
}

.form-label {
    display: flex;
    align-items: center;
    font-size: 14px;
    font-weight: 600;
    color: #374151;
    margin-bottom: 10px;
}

.required {
    color: #ff6b6b;
    margin-left: 2px;
}

.form-input {
    width: 100%;
    padding: 14px 16px;
    border: 2px solid #e5e7eb;
    border-radius: 12px;
    font-size: 14px;
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    background: #fff;
}

.form-input::placeholder {
    color: #9ca3af;
}

.form-input:hover {
    border-color: #d1d5db;
}

.form-input:focus {
    outline: none;
    border-color: #667eea;
    box-shadow: 
        0 0 0 4px rgba(102, 126, 234, 0.1),
        0 2px 8px rgba(102, 126, 234, 0.1);
}

.form-input.input-error {
    border-color: #ff6b6b;
    background: linear-gradient(135deg, #fff5f5 0%, #fff 100%);
    animation: shake 0.4s ease-in-out;
}

@keyframes shake {
    0%, 100% { transform: translateX(0); }
    25% { transform: translateX(-4px); }
    75% { transform: translateX(4px); }
}

.error-message {
    display: flex;
    align-items: center;
    gap: 6px;
    color: #ff6b6b;
    font-size: 12px;
    margin-top: 8px;
    padding-left: 4px;
}

.error-message::before {
    content: '!';
    width: 16px;
    height: 16px;
    background: rgba(255, 107, 107, 0.1);
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 10px;
    font-weight: bold;
}

.level-display {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 12px 16px;
    background: linear-gradient(135deg, #f8fafc 0%, #f1f5f9 100%);
    border-radius: 12px;
}

.level-badge {
    display: inline-flex;
    align-items: center;
    padding: 8px 16px;
    border-radius: 24px;
    font-size: 13px;
    font-weight: 600;
    letter-spacing: 0.3px;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.level-badge.level-1 {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
}

.level-badge.level-2 {
    background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
    color: white;
}

.level-badge.level-3 {
    background: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%);
    color: white;
}

.parent-info {
    font-size: 13px;
    color: #6b7280;
    display: flex;
    align-items: center;
    gap: 6px;
}

.parent-info::before {
    content: '→';
    color: #d1d5db;
}

.form-tips {
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 14px 16px;
    background: linear-gradient(135deg, #eef2ff 0%, #e0e7ff 100%);
    border-radius: 12px;
    font-size: 13px;
    color: #667eea;
    margin-top: 20px;
    border: 1px solid rgba(102, 126, 234, 0.2);
}

.form-tips svg {
    flex-shrink: 0;
}

.modal-footer {
    display: flex;
    justify-content: flex-end;
    gap: 12px;
    padding: 20px 28px;
    border-top: 1px solid #f0f0f0;
    background: linear-gradient(180deg, #fafbfc 0%, #f5f7fa 100%);
}

.btn-cancel,
.btn-confirm {
    padding: 12px 28px;
    border-radius: 12px;
    font-size: 14px;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
}

.btn-cancel {
    background: white;
    border: 2px solid #e5e7eb;
    color: #6b7280;
}

.btn-cancel:hover {
    border-color: #d1d5db;
    background: #f9fafb;
    color: #374151;
    transform: translateY(-1px);
}

.btn-confirm {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    border: none;
    color: white;
    box-shadow: 0 4px 14px rgba(102, 126, 234, 0.35);
}

.btn-confirm:hover:not(:disabled) {
    transform: translateY(-2px);
    box-shadow: 0 6px 20px rgba(102, 126, 234, 0.45);
}

.btn-confirm:active:not(:disabled) {
    transform: translateY(0);
}

.btn-confirm:disabled {
    opacity: 0.6;
    cursor: not-allowed;
    transform: none;
}

/* 多值输入组件样式 */
.multi-value-input-container {
    display: flex;
    flex-direction: column;
    gap: 10px;
}

.value-tags-container {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    min-height: 32px;
    padding: 8px;
    background: #f8fafc;
    border-radius: 10px;
    border: 1px dashed #e5e7eb;
}

.value-tag-item {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 6px 12px;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    border-radius: 16px;
    font-size: 13px;
    font-weight: 500;
    box-shadow: 0 2px 6px rgba(102, 126, 234, 0.3);
    transition: all 0.2s ease;
}

.value-tag-item.dynamic {
    background: linear-gradient(135deg, #fa8c16 0%, #fa541c 100%);
    box-shadow: 0 2px 6px rgba(250, 140, 22, 0.3);
}

.value-tag-item:hover {
    transform: translateY(-1px);
    box-shadow: 0 4px 10px rgba(102, 126, 234, 0.4);
}

.value-tag-item.dynamic:hover {
    box-shadow: 0 4px 10px rgba(250, 140, 22, 0.4);
}

.tag-value {
    max-width: 120px;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
}

.tag-remove-btn {
    display: flex;
    align-items: center;
    justify-content: center;
    width: 16px;
    height: 16px;
    border-radius: 50%;
    background: rgba(255, 255, 255, 0.3);
    border: none;
    color: white;
    cursor: pointer;
    transition: all 0.2s ease;
    flex-shrink: 0;
}

.tag-remove-btn:hover {
    background: rgba(255, 255, 255, 0.5);
    transform: scale(1.1);
}

.value-input-wrapper {
    display: flex;
    align-items: center;
    gap: 8px;
    padding: 4px;
    background: #fff;
    border: 2px solid #e5e7eb;
    border-radius: 12px;
    transition: all 0.3s ease;
}

.value-input-wrapper:focus-within {
    border-color: #667eea;
    box-shadow: 0 0 0 4px rgba(102, 126, 234, 0.1);
}

.value-input-wrapper.has-error {
    border-color: #ff6b6b;
    background: linear-gradient(135deg, #fff5f5 0%, #fff 100%);
}

.value-input {
    flex: 1;
    border: none;
    outline: none;
    padding: 10px 14px;
    font-size: 14px;
    background: transparent;
    color: #1a1a2e;
}

.value-input::placeholder {
    color: #9ca3af;
}

.add-value-btn {
    display: flex;
    align-items: center;
    justify-content: center;
    width: 36px;
    height: 36px;
    border-radius: 10px;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    border: none;
    cursor: pointer;
    transition: all 0.2s ease;
    box-shadow: 0 2px 6px rgba(102, 126, 234, 0.3);
}

.add-value-btn.dynamic {
    background: linear-gradient(135deg, #fa8c16 0%, #fa541c 100%);
    box-shadow: 0 2px 6px rgba(250, 140, 22, 0.3);
}

.add-value-btn:hover:not(:disabled) {
    transform: scale(1.05);
    box-shadow: 0 4px 10px rgba(102, 126, 234, 0.4);
}

.add-value-btn.dynamic:hover:not(:disabled) {
    box-shadow: 0 4px 10px rgba(250, 140, 22, 0.4);
}

.add-value-btn:disabled {
    opacity: 0.5;
    cursor: not-allowed;
    transform: none;
}

.value-input-tips {
    display: flex;
    align-items: center;
    gap: 6px;
    font-size: 12px;
    color: #8c8c8c;
}

.value-input-tips svg {
    flex-shrink: 0;
    color: #667eea;
}

/* 标签动画 */
.value-tag-enter-active,
.value-tag-leave-active {
    transition: all 0.3s ease;
}

.value-tag-enter-from {
    opacity: 0;
    transform: scale(0.5) translateY(-10px);
}

.value-tag-leave-to {
    opacity: 0;
    transform: scale(0.5) translateX(10px);
}

.value-tag-move {
    transition: transform 0.3s ease;
}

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
    box-shadow: 
        0 25px 50px -12px rgba(0, 0, 0, 0.25),
        0 0 0 1px rgba(255, 255, 255, 0.1) inset;
    position: relative;
    overflow: hidden;
}

.confirm-modal::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    height: 4px;
    background: linear-gradient(90deg, #ff6b6b 0%, #ee5a5a 50%, #ff6b6b 100%);
    background-size: 200% 100%;
    animation: gradientMove 2s ease infinite;
}

@keyframes gradientMove {
    0% { background-position: 0% 0%; }
    50% { background-position: 100% 0%; }
    100% { background-position: 0% 0%; }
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
    background: linear-gradient(135deg, #fff2f0 0%, #ffebe8 100%);
    box-shadow: 
        0 8px 24px rgba(255, 107, 107, 0.2),
        inset 0 2px 4px rgba(255, 255, 255, 0.8);
    animation: dangerPulse 1.5s ease-in-out infinite;
}

.confirm-icon.warning-icon {
    background: linear-gradient(135deg, #fff7e6 0%, #ffecc7 100%);
    box-shadow: 
        0 8px 24px rgba(250, 173, 20, 0.2),
        inset 0 2px 4px rgba(255, 255, 255, 0.8);
    animation: warningPulse 1.5s ease-in-out infinite;
}

.confirm-icon svg {
    color: #ff6b6b;
    filter: drop-shadow(0 2px 4px rgba(255, 107, 107, 0.3));
}

.confirm-icon.warning-icon svg {
    color: #faad14;
    filter: drop-shadow(0 2px 4px rgba(250, 173, 20, 0.3));
}

@keyframes dangerPulse {
    0%, 100% { 
        box-shadow: 
            0 8px 24px rgba(255, 107, 107, 0.2),
            inset 0 2px 4px rgba(255, 255, 255, 0.8),
            0 0 0 0 rgba(255, 107, 107, 0.4); 
    }
    50% { 
        box-shadow: 
            0 8px 24px rgba(255, 107, 107, 0.2),
            inset 0 2px 4px rgba(255, 255, 255, 0.8),
            0 0 0 16px rgba(255, 107, 107, 0); 
    }
}

@keyframes warningPulse {
    0%, 100% { 
        box-shadow: 
            0 8px 24px rgba(250, 173, 20, 0.2),
            inset 0 2px 4px rgba(255, 255, 255, 0.8),
            0 0 0 0 rgba(250, 173, 20, 0.4); 
    }
    50% { 
        box-shadow: 
            0 8px 24px rgba(250, 173, 20, 0.2),
            inset 0 2px 4px rgba(255, 255, 255, 0.8),
            0 0 0 16px rgba(250, 173, 20, 0); 
    }
}

.confirm-icon-wrapper.warning {
    margin-bottom: 24px;
}

.confirm-title {
    font-size: 22px;
    font-weight: 700;
    color: #1a1a2e;
    margin: 0 0 12px 0;
    letter-spacing: -0.3px;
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
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    border: none;
    min-width: 120px;
}

.confirm-btn.cancel {
    background: #f5f5f5;
    color: #6b7280;
    border: 2px solid transparent;
}

.confirm-btn.cancel:hover {
    background: #ebebeb;
    color: #374151;
    transform: translateY(-2px);
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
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

.confirm-btn.danger:active:not(:disabled) {
    transform: translateY(0);
}

.confirm-btn.danger:disabled {
    opacity: 0.6;
    cursor: not-allowed;
    transform: none;
}

.custom-toast {
    position: fixed;
    top: 24px;
    right: 24px;
    min-width: 360px;
    max-width: 460px;
    background: linear-gradient(180deg, #ffffff 0%, #fafbfc 100%);
    border-radius: 16px;
    box-shadow: 
        0 10px 40px rgba(0, 0, 0, 0.12),
        0 0 0 1px rgba(0, 0, 0, 0.03);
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

.custom-toast.success::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    height: 2px;
    background: linear-gradient(90deg, #52c41a 0%, #389e0d 100%);
}

.custom-toast.error {
    border-left: 5px solid #ff6b6b;
}

.custom-toast.error::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    height: 2px;
    background: linear-gradient(90deg, #ff6b6b 0%, #ee5a5a 100%);
}

.custom-toast.warning {
    border-left: 5px solid #faad14;
}

.custom-toast.warning::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    height: 2px;
    background: linear-gradient(90deg, #faad14 0%, #d48806 100%);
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
    letter-spacing: -0.2px;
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
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    margin-top: -2px;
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
    box-shadow: 0 0 8px rgba(82, 196, 26, 0.5);
}

.toast-progress-bar.progress-error {
    background: linear-gradient(90deg, #ff6b6b 0%, #ff9c9c 100%);
    box-shadow: 0 0 8px rgba(255, 107, 107, 0.5);
}

.toast-progress-bar.progress-warning {
    background: linear-gradient(90deg, #faad14 0%, #ffc53d 100%);
    box-shadow: 0 0 8px rgba(250, 173, 20, 0.5);
}

@keyframes progressShrink {
    from {
        transform: scaleX(1);
    }
    to {
        transform: scaleX(0);
    }
}

.modal-enter-active {
    animation: modalIn 0.4s cubic-bezier(0.34, 1.56, 0.64, 1);
}

.modal-leave-active {
    animation: modalOut 0.3s cubic-bezier(0.4, 0, 1, 1);
}

@keyframes modalIn {
    from {
        opacity: 0;
    }
    to {
        opacity: 1;
    }
}

@keyframes modalOut {
    from {
        opacity: 1;
    }
    to {
        opacity: 0;
    }
}

.modal-enter-from .modal-content,
.modal-leave-to .modal-content {
    animation: modalContentOut 0.3s cubic-bezier(0.4, 0, 1, 1) forwards;
}

.modal-enter-active .modal-content {
    animation: modalContentIn 0.4s cubic-bezier(0.34, 1.56, 0.64, 1);
}

@keyframes modalContentIn {
    from {
        opacity: 0;
        transform: scale(0.9) translateY(20px);
    }
    to {
        opacity: 1;
        transform: scale(1) translateY(0);
    }
}

@keyframes modalContentOut {
    from {
        opacity: 1;
        transform: scale(1) translateY(0);
    }
    to {
        opacity: 0;
        transform: scale(0.95) translateY(10px);
    }
}

.confirm-enter-active {
    animation: confirmIn 0.4s cubic-bezier(0.34, 1.56, 0.64, 1);
}

.confirm-leave-active {
    animation: confirmOut 0.3s cubic-bezier(0.4, 0, 1, 1);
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

.confirm-enter-from .confirm-modal,
.confirm-leave-to .confirm-modal {
    animation: confirmModalOut 0.3s cubic-bezier(0.4, 0, 1, 1) forwards;
}

.confirm-enter-active .confirm-modal {
    animation: confirmModalIn 0.4s cubic-bezier(0.34, 1.56, 0.64, 1);
}

@keyframes confirmModalIn {
    from {
        opacity: 0;
        transform: scale(0.85);
    }
    to {
        opacity: 1;
        transform: scale(1);
    }
}

@keyframes confirmModalOut {
    from {
        opacity: 1;
        transform: scale(1);
    }
    to {
        opacity: 0;
        transform: scale(0.9);
    }
}

.toast-enter-active {
    animation: toastIn 0.5s cubic-bezier(0.34, 1.56, 0.64, 1);
}

.toast-leave-active {
    animation: toastOut 0.35s cubic-bezier(0.4, 0, 1, 1);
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

@media (max-width: 768px) {
    .page-header {
        flex-direction: column;
        gap: 16px;
        align-items: flex-start;
    }
    
    .header-actions {
        width: 100%;
        justify-content: flex-end;
    }
    
    .classify-toolbar {
        flex-direction: column;
        gap: 12px;
        align-items: flex-start;
    }
    
    .toolbar-left,
    .toolbar-right {
        width: 100%;
    }
    
    .search-input {
        width: 100%;
    }
    
    .classify-content {
        padding: 16px;
    }
    
    .modal-content {
        width: 95%;
        max-height: 90vh;
        overflow-y: auto;
    }
    
    .attribute-modal {
        width: 95%;
    }
    
    .type-selector {
        flex-direction: column;
    }
    
    .type-option {
        flex-direction: row;
        justify-content: flex-start;
        gap: 12px;
    }
    
    .value-tag-item {
        max-width: 100%;
    }
    
    .tag-value {
        max-width: 80px;
    }
    
    .value-tags-container {
        max-height: 150px;
        overflow-y: auto;
    }
}

/* 属性弹窗样式 */
.attribute-modal {
    width: 520px;
}

.classify-info {
    padding: 12px 16px;
    background: linear-gradient(135deg, #f8fafc 0%, #f1f5f9 100%);
    border-radius: 12px;
}

.classify-name {
    font-size: 14px;
    font-weight: 500;
    color: #1a1a2e;
}

.form-input {
    width: 100%;
    padding: 12px 16px;
    border: 2px solid #e5e7eb;
    border-radius: 12px;
    font-size: 14px;
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    background: #fff;
}

.form-input::placeholder {
    color: #9ca3af;
}

.form-input:hover {
    border-color: #d1d5db;
}

.form-input:focus {
    outline: none;
    border-color: #667eea;
    box-shadow: 
        0 0 0 4px rgba(102, 126, 234, 0.1),
        0 2px 8px rgba(102, 126, 234, 0.1);
}

.form-input.input-error {
    border-color: #ff6b6b;
    background: linear-gradient(135deg, #fff5f5 0%, #fff 100%);
}

.error-message {
    display: flex;
    align-items: center;
    gap: 6px;
    color: #ff6b6b;
    font-size: 12px;
    margin-top: 8px;
    padding-left: 4px;
}

.required {
    color: #ff6b6b;
    margin-left: 2px;
}

.type-selector {
    display: flex;
    gap: 12px;
}

.type-option {
    flex: 1;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 6px;
    padding: 14px 12px;
    background: #f8fafc;
    border: 2px solid #e5e7eb;
    border-radius: 12px;
    cursor: pointer;
    transition: all 0.2s ease;
}

.type-option:hover {
    border-color: #d1d5db;
    background: #f1f5f9;
}

.type-option.active {
    border-color: #667eea;
    background: linear-gradient(135deg, #eef2ff 0%, #e0e7ff 100%);
}

.type-label {
    font-size: 14px;
    font-weight: 600;
    color: #374151;
}

.type-option.active .type-label {
    color: #667eea;
}

.type-desc {
    font-size: 11px;
    color: #9ca3af;
}

.type-option.active .type-desc {
    color: #667eea;
}

.modal-footer {
    display: flex;
    justify-content: flex-end;
    gap: 12px;
    padding: 20px 28px;
    border-top: 1px solid #f0f0f0;
    background: linear-gradient(180deg, #fafbfc 0%, #f5f7fa 100%);
}

.btn-cancel,
.btn-confirm {
    padding: 12px 28px;
    border-radius: 12px;
    font-size: 14px;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
}

.btn-cancel {
    background: white;
    border: 2px solid #e5e7eb;
    color: #6b7280;
}

.btn-cancel:hover {
    border-color: #d1d5db;
    background: #f9fafb;
    color: #374151;
    transform: translateY(-1px);
}

.btn-confirm {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    border: none;
    color: white;
    box-shadow: 0 4px 14px rgba(102, 126, 234, 0.35);
}

.btn-confirm:hover:not(:disabled) {
    transform: translateY(-2px);
    box-shadow: 0 6px 20px rgba(102, 126, 234, 0.45);
}

.btn-confirm:active:not(:disabled) {
    transform: translateY(0);
}

.btn-confirm:disabled {
    opacity: 0.6;
    cursor: not-allowed;
    transform: none;
}
</style>
