<template>
    <div class="classify-item">
        <div 
            class="item-header" 
            :class="{ 
                'has-children': hasChildren,
                'is-expanded': isExpanded,
                'highlight': isHighlighted,
                'is-level-3': item.level === 3
            }"
            :style="{ paddingLeft: (level - 1) * 24 + 16 + 'px' }"
        >
            <div class="item-left">
                <span 
                    v-if="hasChildren" 
                    class="expand-icon" 
                    @click.stop="$emit('toggle', item.id)"
                >
                    <svg 
                        width="16" 
                        height="16" 
                        viewBox="0 0 24 24" 
                        fill="none" 
                        stroke="currentColor" 
                        stroke-width="2"
                        :class="{ rotated: isExpanded }"
                    >
                        <polyline points="9 18 15 12 9 6"/>
                    </svg>
                </span>
                <span v-else class="expand-placeholder"></span>
                
                <span class="level-indicator" :class="'level-' + item.level">
                    {{ item.level }}
                </span>
                
                <span class="item-name" v-html="highlightedName"></span>
                
                <span v-if="hasChildren" class="children-count">
                    {{ childrenCount }}项
                </span>
            </div>
            
            <div class="item-actions" v-if="canWrite">
                <button 
                    v-if="item.level < 3" 
                    class="action-btn add-btn" 
                    @click.stop="$emit('add', item)"
                    title="添加子分类"
                >
                    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                        <line x1="12" y1="5" x2="12" y2="19"/>
                        <line x1="5" y1="12" x2="19" y2="12"/>
                    </svg>
                </button>
                <button 
                    class="action-btn edit-btn" 
                    @click.stop="$emit('edit', item)"
                    title="编辑分类"
                >
                    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                        <path d="M11 4H4a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7"/>
                        <path d="M18.5 2.5a2.121 2.121 0 0 1 3 3L12 15l-4 1 1-4 9.5-9.5z"/>
                    </svg>
                </button>
                <button 
                    class="action-btn delete-btn" 
                    @click.stop="$emit('delete', item)"
                    title="删除分类"
                >
                    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                        <polyline points="3 6 5 6 21 6"/>
                        <path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"/>
                    </svg>
                </button>
            </div>
        </div>
        
        <!-- 三级分类属性显示区域 -->
        <div 
            v-if="item.level === 3 && !hasChildren" 
            class="attributes-section"
            :style="{ paddingLeft: (level - 1) * 24 + 16 + 'px' }"
        >
            <div class="attributes-header">
                <div class="attributes-header-left" @click="toggleAttributes">
                    <svg 
                        width="14" 
                        height="14" 
                        viewBox="0 0 24 24" 
                        fill="none" 
                        stroke="currentColor" 
                        stroke-width="2"
                        :class="{ rotated: showAttributes }"
                    >
                        <polyline points="9 18 15 12 9 6"/>
                    </svg>
                    <span class="attributes-title">属性信息</span>
                    <span class="attributes-count" v-if="attributeCount > 0">{{ attributeCount }}个</span>
                    <span class="attributes-empty-hint" v-else>暂无属性</span>
                </div>
                <button 
                    v-if="canWrite"
                    class="add-attribute-btn" 
                    @click.stop="handleAddAttribute"
                    title="添加属性"
                >
                    <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                        <line x1="12" y1="5" x2="12" y2="19"/>
                        <line x1="5" y1="12" x2="19" y2="12"/>
                    </svg>
                    <span>添加</span>
                </button>
            </div>
            
            <Transition name="attributes">
                <div v-if="showAttributes" class="attributes-content">
                    <div v-if="attributesLoading" class="attributes-loading">
                        <div class="mini-spinner"></div>
                        <span>加载中...</span>
                    </div>
                    
                    <div v-else-if="attributes.length === 0" class="attributes-empty">
                        <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">
                            <circle cx="12" cy="12" r="10"/>
                            <path d="M12 8v4M12 16h.01"/>
                        </svg>
                        <span>该分类暂无属性信息</span>
                    </div>
                    
                    <div v-else class="attributes-list">
                        <div 
                            v-for="attr in attributes" 
                            :key="attr.id" 
                            class="attribute-item"
                        >
                            <div class="attribute-header-row">
                                <span class="attribute-name">{{ attr.name }}</span>
                                <span class="attribute-type" :class="'type-' + attr._type">{{ getTypeName(attr._type) }}</span>
                                <div class="attribute-actions" v-if="canWrite">
                                    <button 
                                        class="attribute-edit-btn" 
                                        @click.stop="handleEditAttribute(attr)"
                                        title="编辑属性"
                                    >
                                        <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                                            <path d="M11 4H4a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7"/>
                                            <path d="M18.5 2.5a2.121 2.121 0 0 1 3 3L12 15l-4 1 1-4 9.5-9.5z"/>
                                        </svg>
                                    </button>
                                    <button 
                                        class="attribute-delete-btn" 
                                        @click.stop="handleDeleteAttribute(attr)"
                                        title="删除属性"
                                    >
                                        <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                                            <line x1="18" y1="6" x2="6" y2="18"/>
                                            <line x1="6" y1="6" x2="18" y2="18"/>
                                        </svg>
                                    </button>
                                </div>
                            </div>
                            <div class="attribute-values-container">
                                <!-- 动态类型：多值标签组显示 -->
                                <template v-if="attr._type === 'dynamic'">
                                    <TransitionGroup name="tag-list" tag="div" class="value-tags-wrapper">
                                        <span 
                                            v-for="(val, idx) in getAttributeValues(attr.value)" 
                                            :key="`${attr.id}-${idx}`"
                                            class="value-tag dynamic-tag"
                                            :title="val"
                                        >
                                            <span class="tag-text">{{ val }}</span>
                                        </span>
                                    </TransitionGroup>
                                    <span v-if="getAttributeValues(attr.value).length === 0" class="no-value-hint">
                                        暂无属性值
                                    </span>
                                </template>
                                <!-- 静态/输入类型：单值显示 -->
                                <template v-else>
                                    <span class="single-value" :title="attr.value">
                                        {{ attr.value || '暂无属性值' }}
                                    </span>
                                </template>
                            </div>
                        </div>
                    </div>
                </div>
            </Transition>
        </div>
        
        <Transition name="children">
            <div v-if="hasChildren && isExpanded" class="item-children">
                <div v-if="isLoadingChildren" class="children-loading">
                    <div class="loading-spinner-small"></div>
                    <span>加载子分类中...</span>
                </div>
                
                <div v-else-if="hasLoadError" class="children-error">
                    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                        <circle cx="12" cy="12" r="10"/>
                        <path d="M12 8v4M12 16h.01"/>
                    </svg>
                    <span>加载失败</span>
                    <button class="retry-btn" @click.stop="handleRetryLoad">
                        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                            <path d="M23 4v6h-6M1 20v-6h6"/>
                            <path d="M3.51 9a9 9 0 0 1 14.85-3.36L23 10M1 14l4.64 4.36A9 9 0 0 0 20.49 15"/>
                        </svg>
                        重试
                    </button>
                </div>
                
                <ClassifyItem
                    v-else
                    v-for="child in item.children"
                    :key="child.id"
                    :item="child"
                    :level="level + 1"
                    :expanded-ids="expandedIds"
                    :can-write="canWrite"
                    :search-keyword="searchKeyword"
                    :loading-children="loadingChildren"
                    :load-children-error="loadChildrenError"
                    @toggle="$emit('toggle', $event)"
                    @add="$emit('add', $event)"
                    @edit="$emit('edit', $event)"
                    @delete="$emit('delete', $event)"
                    @delete-attribute="$emit('delete-attribute', $event)"
                    @add-attribute="$emit('add-attribute', $event)"
                    @edit-attribute="$emit('edit-attribute', $event)"
                    @retry-load-children="$emit('retry-load-children', $event)"
                />
            </div>
        </Transition>
    </div>
</template>

<script setup>
import { ref, computed, watch } from 'vue'
import { getAttributeList } from '../api/index'

const props = defineProps({
    item: {
        type: Object,
        required: true
    },
    level: {
        type: Number,
        default: 1
    },
    expandedIds: {
        type: Array,
        default: () => []
    },
    canWrite: {
        type: Boolean,
        default: false
    },
    searchKeyword: {
        type: String,
        default: ''
    },
    loadingChildren: {
        type: Object,
        default: () => ({})
    },
    loadChildrenError: {
        type: Object,
        default: () => ({})
    }
})

const emit = defineEmits(['toggle', 'add', 'edit', 'delete', 'delete-attribute', 'add-attribute', 'edit-attribute', 'retry-load-children'])

const hasChildren = computed(() => {
    return props.item.has_children || (props.item.children && props.item.children.length > 0)
})

const childrenCount = computed(() => {
    if (props.item.children_count !== undefined) {
        return props.item.children_count
    }
    return props.item.children ? props.item.children.length : 0
})

const isExpanded = computed(() => {
    return props.expandedIds.includes(props.item.id)
})

const isHighlighted = computed(() => {
    if (!props.searchKeyword) return false
    return props.item.name.toLowerCase().includes(props.searchKeyword.toLowerCase())
})

const attributeCount = computed(() => {
    return props.item.attribute_count || 0
})

const isLoadingChildren = computed(() => {
    return props.loadingChildren[props.item.id] || false
})

const hasLoadError = computed(() => {
    return !!props.loadChildrenError[props.item.id]
})

const highlightedName = computed(() => {
    if (!props.searchKeyword) return props.item.name
    
    const keyword = props.searchKeyword.toLowerCase()
    const name = props.item.name
    const lowerName = name.toLowerCase()
    const index = lowerName.indexOf(keyword)
    
    if (index === -1) return name
    
    const before = name.slice(0, index)
    const match = name.slice(index, index + keyword.length)
    const after = name.slice(index + keyword.length)
    
    return `${before}<span class="highlight-text">${match}</span>${after}`
})

const showAttributes = ref(false)
const attributes = ref([])
const attributesLoading = ref(false)
const attributesLoaded = ref(false)

/**
 * 切换属性显示状态
 */
const toggleAttributes = async () => {
    showAttributes.value = !showAttributes.value
    if (showAttributes.value && !attributesLoaded.value) {
        await fetchAttributes()
    }
}

/**
 * 获取属性列表
 */
const fetchAttributes = async () => {
    if (props.item.level !== 3) return
    
    attributesLoading.value = true
    try {
        const res = await getAttributeList(props.item.id)
        if (res && res.attribute_list) {
            attributes.value = res.attribute_list
        } else if (res && res.data && res.data.attribute_list) {
            attributes.value = res.data.attribute_list
        } else {
            attributes.value = []
        }
        attributesLoaded.value = true
    } catch (error) {
        console.error('获取属性列表失败:', error)
        attributes.value = []
    } finally {
        attributesLoading.value = false
    }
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
 * 解析属性值为数组
 * 支持逗号分隔的字符串，返回值数组
 * @param {string} value - 属性值字符串
 * @returns {Array<string>} 属性值数组
 */
const getAttributeValues = (value) => {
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
 * 处理删除属性
 * @param {Object} attr - 属性对象
 */
const handleDeleteAttribute = (attr) => {
    emit('delete-attribute', {
        classifyId: props.item.id,
        attributeId: attr.id,
        attributeName: attr.name
    })
}

/**
 * 处理编辑属性
 * @param {Object} attr - 属性对象
 */
const handleEditAttribute = (attr) => {
    emit('edit-attribute', {
        classifyId: props.item.id,
        classifyName: props.item.name,
        attributeId: attr.id,
        attributeName: attr.name,
        attributeValue: attr.value,
        attributeType: attr._type
    })
}

/**
 * 处理添加属性
 */
const handleAddAttribute = () => {
    emit('add-attribute', {
        classifyId: props.item.id,
        classifyName: props.item.name
    })
}

/**
 * 处理重试加载子分类
 */
const handleRetryLoad = () => {
    emit('retry-load-children', {
        parentId: props.item.id,
        item: props.item
    })
}

/**
 * 刷新属性列表（供父组件调用）
 */
const refreshAttributes = async () => {
    attributesLoaded.value = false
    if (showAttributes.value) {
        await fetchAttributes()
    }
}

/**
 * 从属性列表中移除指定属性
 * @param {number} attributeId - 属性ID
 */
const removeAttribute = (attributeId) => {
    attributes.value = attributes.value.filter(attr => attr.id !== attributeId)
}

watch(() => props.item, (newItem, oldItem) => {
    if (newItem && oldItem && newItem.id === oldItem.id) {
        attributesLoaded.value = false
        attributes.value = []
        if (showAttributes.value) {
            fetchAttributes()
        }
    }
}, { deep: true })

defineExpose({
    refreshAttributes,
    removeAttribute
})
</script>

<style scoped>
.classify-item {
    width: 100%;
}

.item-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 14px 16px;
    border-bottom: 1px solid #f0f0f0;
    transition: all 0.2s ease;
    cursor: default;
}

.item-header:hover {
    background: linear-gradient(90deg, #f8f9ff 0%, #fff 100%);
}

.item-header.has-children {
    cursor: pointer;
}

.item-header.highlight {
    background: linear-gradient(90deg, #fff7e6 0%, #fff 100%);
}

.item-header.is-level-3 {
    border-bottom: none;
}

.item-left {
    display: flex;
    align-items: center;
    gap: 12px;
    flex: 1;
    min-width: 0;
}

.expand-icon {
    display: flex;
    align-items: center;
    justify-content: center;
    width: 24px;
    height: 24px;
    border-radius: 6px;
    cursor: pointer;
    color: #8c8c8c;
    transition: all 0.2s ease;
}

.expand-icon:hover {
    background: #e8e8e8;
    color: #595959;
}

.expand-icon svg {
    transition: transform 0.3s ease;
}

.expand-icon svg.rotated {
    transform: rotate(90deg);
}

.expand-placeholder {
    width: 24px;
    height: 24px;
}

.level-indicator {
    display: flex;
    align-items: center;
    justify-content: center;
    width: 22px;
    height: 22px;
    border-radius: 6px;
    font-size: 12px;
    font-weight: 600;
    flex-shrink: 0;
}

.level-indicator.level-1 {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
}

.level-indicator.level-2 {
    background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
    color: white;
}

.level-indicator.level-3 {
    background: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%);
    color: white;
}

.item-name {
    font-size: 14px;
    font-weight: 500;
    color: #1a1a2e;
    flex: 1;
    min-width: 0;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
}

.item-name :deep(.highlight-text) {
    background: linear-gradient(135deg, #fff7e6 0%, #ffecc7 100%);
    color: #fa8c16;
    padding: 2px 4px;
    border-radius: 4px;
    font-weight: 600;
}

.children-count {
    font-size: 12px;
    color: #8c8c8c;
    background: #f5f5f5;
    padding: 2px 8px;
    border-radius: 10px;
    flex-shrink: 0;
}

.item-actions {
    display: flex;
    gap: 8px;
    opacity: 0;
    transition: opacity 0.2s ease;
}

.item-header:hover .item-actions {
    opacity: 1;
}

.action-btn {
    display: flex;
    align-items: center;
    justify-content: center;
    width: 28px;
    height: 28px;
    border: none;
    border-radius: 6px;
    cursor: pointer;
    transition: all 0.2s ease;
}

.action-btn.add-btn {
    background: linear-gradient(135deg, #e6f7ff 0%, #bae7ff 100%);
    color: #1890ff;
}

.action-btn.add-btn:hover {
    background: linear-gradient(135deg, #1890ff 0%, #096dd9 100%);
    color: white;
    transform: scale(1.1);
}

.action-btn.edit-btn {
    background: linear-gradient(135deg, #f0f5ff 0%, #d6e4ff 100%);
    color: #667eea;
}

.action-btn.edit-btn:hover {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    transform: scale(1.1);
}

.action-btn.delete-btn {
    background: linear-gradient(135deg, #fff1f0 0%, #ffccc7 100%);
    color: #ff6b6b;
}

.action-btn.delete-btn:hover {
    background: linear-gradient(135deg, #ff6b6b 0%, #ee5a5a 100%);
    color: white;
    transform: scale(1.1);
}

/* 属性区域样式 */
.attributes-section {
    background: linear-gradient(180deg, #fafbfc 0%, #f5f7fa 100%);
    border-bottom: 1px solid #f0f0f0;
    padding-right: 16px;
}

.attributes-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
    padding: 10px 0;
    color: #8c8c8c;
    font-size: 13px;
    transition: all 0.2s ease;
}

.attributes-header-left {
    display: flex;
    align-items: center;
    gap: 8px;
    cursor: pointer;
    transition: all 0.2s ease;
}

.attributes-header-left:hover {
    color: #667eea;
}

.add-attribute-btn {
    display: flex;
    align-items: center;
    gap: 4px;
    padding: 4px 10px;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    border: none;
    border-radius: 12px;
    font-size: 12px;
    cursor: pointer;
    transition: all 0.2s ease;
    box-shadow: 0 2px 6px rgba(102, 126, 234, 0.3);
}

.add-attribute-btn:hover {
    transform: translateY(-1px);
    box-shadow: 0 4px 10px rgba(102, 126, 234, 0.4);
}

.add-attribute-btn svg {
    flex-shrink: 0;
}

.attributes-header svg {
    transition: transform 0.3s ease;
}

.attributes-header svg.rotated {
    transform: rotate(90deg);
}

.attributes-title {
    font-weight: 500;
}

.attributes-count {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    padding: 2px 8px;
    border-radius: 10px;
    font-size: 11px;
}

.attributes-empty-hint {
    color: #bfbfbf;
    font-size: 12px;
}

.attributes-content {
    padding-bottom: 12px;
}

.attributes-loading {
    display: flex;
    align-items: center;
    gap: 8px;
    padding: 16px;
    color: #8c8c8c;
    font-size: 13px;
}

.mini-spinner {
    width: 16px;
    height: 16px;
    border: 2px solid #f0f0f0;
    border-top-color: #667eea;
    border-radius: 50%;
    animation: spin 0.8s linear infinite;
}

@keyframes spin {
    to { transform: rotate(360deg); }
}

.attributes-empty {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 8px;
    padding: 20px;
    color: #bfbfbf;
    font-size: 13px;
}

.attributes-list {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
}

.attribute-item {
    display: flex;
    flex-direction: column;
    gap: 8px;
    background: white;
    border: 1px solid #e8ecf0;
    border-radius: 10px;
    padding: 10px 14px;
    transition: all 0.25s ease;
    position: relative;
    min-width: 200px;
}

.attribute-item:hover {
    border-color: #667eea;
    box-shadow: 0 4px 12px rgba(102, 126, 234, 0.12);
    transform: translateY(-1px);
}

.attribute-header-row {
    display: flex;
    align-items: center;
    gap: 8px;
}

.attribute-name {
    font-size: 13px;
    font-weight: 600;
    color: #1a1a2e;
}

.attribute-type {
    font-size: 10px;
    padding: 2px 6px;
    border-radius: 4px;
    font-weight: 500;
    flex-shrink: 0;
}

.attribute-type.type-static {
    background: linear-gradient(135deg, #e6f7ff 0%, #bae7ff 100%);
    color: #1890ff;
}

.attribute-type.type-dynamic {
    background: linear-gradient(135deg, #fff7e6 0%, #ffecc7 100%);
    color: #fa8c16;
}

.attribute-type.type-input {
    background: linear-gradient(135deg, #f6ffed 0%, #d9f7be 100%);
    color: #52c41a;
}

.attribute-values-container {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 6px;
    min-height: 24px;
}

.value-tags-wrapper {
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
    flex: 1;
}

.value-tag {
    display: inline-flex;
    align-items: center;
    gap: 4px;
    padding: 4px 10px;
    background: linear-gradient(135deg, #f0f5ff 0%, #e6f0ff 100%);
    border: 1px solid #d6e4ff;
    border-radius: 14px;
    font-size: 12px;
    color: #667eea;
    max-width: 120px;
    transition: all 0.2s ease;
    cursor: default;
}

.value-tag:hover {
    background: linear-gradient(135deg, #e6f0ff 0%, #d6e4ff 100%);
    border-color: #667eea;
    transform: scale(1.02);
}

.tag-text {
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
}

.no-value-hint {
    font-size: 12px;
    color: #bfbfbf;
    font-style: italic;
}

.single-value {
    font-size: 13px;
    color: #595959;
    background: linear-gradient(135deg, #f5f7fa 0%, #f0f2f5 100%);
    padding: 6px 12px;
    border-radius: 8px;
    display: inline-block;
    max-width: 200px;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
}

.value-tag.dynamic-tag {
    background: linear-gradient(135deg, #fff7e6 0%, #ffecc7 100%);
    border: 1px solid #ffd591;
    color: #fa8c16;
}

.attribute-actions {
    display: flex;
    gap: 6px;
    margin-left: auto;
    opacity: 0;
    transition: opacity 0.2s ease;
}

.attribute-item:hover .attribute-actions,
.attribute-header-row:hover .attribute-actions {
    opacity: 1;
}

.attribute-edit-btn {
    width: 20px;
    height: 20px;
    border-radius: 50%;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    border: none;
    cursor: pointer;
    display: flex;
    align-items: center;
    justify-content: center;
    transition: all 0.2s ease;
    box-shadow: 0 2px 4px rgba(102, 126, 234, 0.3);
}

.attribute-edit-btn:hover {
    transform: scale(1.15);
    box-shadow: 0 3px 8px rgba(102, 126, 234, 0.4);
}

.attribute-delete-btn {
    width: 20px;
    height: 20px;
    border-radius: 50%;
    background: linear-gradient(135deg, #ff6b6b 0%, #ee5a5a 100%);
    color: white;
    border: none;
    cursor: pointer;
    display: flex;
    align-items: center;
    justify-content: center;
    transition: all 0.2s ease;
    box-shadow: 0 2px 4px rgba(255, 107, 107, 0.3);
}

.attribute-delete-btn:hover {
    transform: scale(1.15);
    box-shadow: 0 3px 8px rgba(255, 107, 107, 0.4);
}

.item-children {
    background: #fafbfc;
}

.children-loading {
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 16px 24px;
    color: #8c8c8c;
    font-size: 13px;
}

.loading-spinner-small {
    width: 18px;
    height: 18px;
    border: 2px solid #f0f0f0;
    border-top-color: #667eea;
    border-radius: 50%;
    animation: spin 0.8s linear infinite;
}

.children-error {
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 16px 24px;
    color: #ff6b6b;
    font-size: 13px;
}

.retry-btn {
    display: flex;
    align-items: center;
    gap: 4px;
    padding: 4px 12px;
    background: linear-gradient(135deg, #ff6b6b 0%, #ee5a5a 100%);
    color: white;
    border: none;
    border-radius: 12px;
    font-size: 12px;
    cursor: pointer;
    transition: all 0.2s ease;
    box-shadow: 0 2px 6px rgba(255, 107, 107, 0.3);
}

.retry-btn:hover {
    transform: translateY(-1px);
    box-shadow: 0 4px 10px rgba(255, 107, 107, 0.4);
}

.children-enter-active,
.children-leave-active {
    transition: all 0.3s ease;
    overflow: hidden;
}

.children-enter-from,
.children-leave-to {
    opacity: 0;
    max-height: 0;
}

.children-enter-to,
.children-leave-from {
    opacity: 1;
    max-height: 2000px;
}

.attributes-enter-active,
.attributes-leave-active {
    transition: all 0.3s ease;
    overflow: hidden;
}

.attributes-enter-from,
.attributes-leave-to {
    opacity: 0;
    max-height: 0;
}

.attributes-enter-to,
.attributes-leave-from {
    opacity: 1;
    max-height: 500px;
}

.tag-list-enter-active,
.tag-list-leave-active {
    transition: all 0.3s ease;
}

.tag-list-enter-from {
    opacity: 0;
    transform: scale(0.5) translateY(-10px);
}

.tag-list-leave-to {
    opacity: 0;
    transform: scale(0.5) translateX(10px);
}

.tag-list-move {
    transition: transform 0.3s ease;
}

@media (max-width: 768px) {
    .item-header {
        padding: 12px 12px;
    }
    
    .item-actions {
        opacity: 1;
    }
    
    .action-btn {
        width: 32px;
        height: 32px;
    }
    
    .attribute-actions {
        opacity: 1;
    }
    
    .attribute-item {
        min-width: 100%;
    }
    
    .value-tag {
        max-width: 100px;
    }
    
    .attributes-list {
        flex-direction: column;
    }
}
</style>
