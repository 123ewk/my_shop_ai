<template>
    <div class="cascader-container" ref="containerRef">
        <div 
            class="cascader-input" 
            :class="{ 'focused': visible, 'disabled': disabled }"
            @click="toggleDropdown"
        >
            <span class="cascader-placeholder" v-if="!selectedLabel">
                {{ placeholder }}
            </span>
            <span class="cascader-selected-label" v-else>
                {{ selectedLabel }}
            </span>
            <svg 
                class="cascader-arrow" 
                width="12" 
                height="12" 
                viewBox="0 0 24 24" 
                fill="none" 
                stroke="currentColor" 
                stroke-width="2"
                :class="{ 'rotated': visible }"
            >
                <polyline points="6 9 12 15 18 9"></polyline>
            </svg>
        </div>
        
        <teleport to="body">
            <transition name="cascader-dropdown">
                <div class="cascader-dropdown-wrapper" v-if="visible" ref="dropdownWrapperRef">
                    <div class="cascader-dropdown" ref="dropdownRef">
                        <div class="cascader-panels">
                            <div 
                                class="cascader-panel" 
                                v-for="(level, index) in optionsStack" 
                                :key="index"
                            >
                                <div 
                                    class="cascader-option"
                                    v-for="option in level.options"
                                    :key="option.id"
                                    :class="{ 
                                        'active': isActive(option, index),
                                        'in-path': isInPath(option, index)
                                    }"
                                    @click="handleOptionClick(option, index)"
                                >
                                    <span class="option-label">{{ option.name }}</span>
                                    <svg 
                                        class="option-arrow" 
                                        width="16" 
                                        height="16" 
                                        viewBox="0 0 24 24" 
                                        fill="none" 
                                        stroke="currentColor" 
                                        stroke-width="2"
                                        v-if="option.children || option.has_children"
                                    >
                                        <polyline points="9 18 15 12 9 6"></polyline>
                                    </svg>
                                </div>
                                <div class="cascader-empty" v-if="level.options.length === 0">
                                    暂无数据
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
            </transition>
        </teleport>
    </div>
</template>

<script setup>
/**
 * 级联选择器组件
 * 支持三级分类选择，懒加载子分类
 */
import { ref, computed, watch, onMounted, onUnmounted } from 'vue'
import { getGoodsClassifyChildren } from '@/api/index'

const props = defineProps({
    /**
     * 选中的值
     */
    modelValue: {
        type: [Number, String, null],
        default: ''
    },
    /**
     * 占位符
     */
    placeholder: {
        type: String,
        default: '请选择'
    },
    /**
     * 是否禁用
     */
    disabled: {
        type: Boolean,
        default: false
    },
    /**
     * 分类级别 (1-3)
     */
    level: {
        type: Number,
        default: 3
    }
})

const emit = defineEmits(['update:modelValue', 'change'])

const containerRef = ref(null)
const dropdownRef = ref(null)
const dropdownWrapperRef = ref(null)
const visible = ref(false)
const selectedValue = ref('')
const selectedPath = ref([]) // 选中的分类路径 [{id, name}]

// 选项栈，每一级的选项
const optionsStack = ref([
    { options: [], loading: false }
])

// 选中显示的标签
const selectedLabel = computed(() => {
    if (selectedPath.value.length === 0) return ''
    return selectedPath.value.map(item => item.name).join(' / ')
})

// 点击外部关闭下拉框
const handleClickOutside = (event) => {
    if (containerRef.value && !containerRef.value.contains(event.target) &&
        dropdownWrapperRef.value && !dropdownWrapperRef.value.contains(event.target)) {
        visible.value = false
    }
}

// 更新下拉框位置
const updateDropdownPosition = () => {
    if (containerRef.value && dropdownWrapperRef.value) {
        const containerRect = containerRef.value.getBoundingClientRect()
        dropdownWrapperRef.value.style.left = `${containerRect.left}px`
        dropdownWrapperRef.value.style.top = `${containerRect.bottom + 8}px`
        // 不设置固定宽度，让内容自适应，但设置最小宽度
        dropdownWrapperRef.value.style.minWidth = `${Math.max(containerRect.width, 200)}px`
    }
}

// 切换下拉框
const toggleDropdown = () => {
    if (props.disabled) return
    visible.value = !visible.value
    if (visible.value) {
        if (optionsStack.value[0].options.length === 0) {
            loadLevelOptions(0, null)
        }
        // 下一帧更新位置，确保 DOM 已经渲染
        setTimeout(() => {
            updateDropdownPosition()
        }, 0)
    }
}

// 加载指定级别的选项
const loadLevelOptions = async (level, parentId) => {
    if (level >= optionsStack.value.length) {
        optionsStack.value.push({ options: [], loading: false })
    }
    
    optionsStack.value[level].loading = true
    
    try {
        const params = { level: level + 1 }
        if (parentId !== null) {
            params.lazy = 1
            params.parent_id = parentId
        }
        
        const res = await getGoodsClassifyChildren(parentId, params)
        if (res && res.classify_list) {
            optionsStack.value[level].options = res.classify_list
        } else if (res && res.data) {
            optionsStack.value[level].options = res.data
        } else {
            optionsStack.value[level].options = []
        }
    } catch (error) {
        console.error('加载分类选项失败:', error)
        optionsStack.value[level].options = []
    } finally {
        optionsStack.value[level].loading = false
    }
}

// 处理选项点击
const handleOptionClick = async (option, levelIndex) => {
    // 更新选中路径
    selectedPath.value = selectedPath.value.slice(0, levelIndex)
    selectedPath.value.push({ id: option.id, name: option.name })
    
    // 检查是否有子分类
    if (option.children || option.has_children) {
        // 加载下一级选项
        await loadLevelOptions(levelIndex + 1, option.id)
    } else {
        // 没有子分类，选中完成
        selectedValue.value = option.id
        emit('update:modelValue', option.id)
        emit('change', option.id, [...selectedPath.value])
        visible.value = false
    }
}

// 判断选项是否激活
const isActive = (option, levelIndex) => {
    if (levelIndex >= selectedPath.value.length) return false
    return selectedPath.value[levelIndex]?.id === option.id
}

// 判断选项是否在路径上
const isInPath = (option, levelIndex) => {
    if (levelIndex >= selectedPath.value.length) return false
    return selectedPath.value[levelIndex]?.id === option.id
}

// 初始化，加载第一级选项
onMounted(() => {
    if (optionsStack.value[0].options.length === 0) {
        loadLevelOptions(0, null)
    }
    // 添加全局点击事件监听
    document.addEventListener('click', handleClickOutside)
})

// 组件卸载时移除事件监听
onUnmounted(() => {
    document.removeEventListener('click', handleClickOutside)
})

// 监听外部值变化
watch(() => props.modelValue, async (newVal) => {
    if (newVal !== selectedValue.value) {
        selectedValue.value = newVal
        // 如果值为空，清空选中路径和选项栈
        if (!newVal) {
            selectedPath.value = []
            optionsStack.value = [{ options: [], loading: false }]
            // 重新加载第一级选项
            setTimeout(() => {
                loadLevelOptions(0, null)
            }, 0)
        }
        // TODO: 如果需要回显，可以在这里实现根据 ID 加载完整路径的逻辑
    }
}, { immediate: true })
</script>

<style scoped>
.cascader-container {
    position: relative;
    width: 100%;
}

.cascader-input {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 10px 14px;
    border: 2px solid #e5e7eb;
    border-radius: 8px;
    background: #fff;
    cursor: pointer;
    transition: all 0.3s ease;
    height: 42px;
    box-sizing: border-box;
}

.cascader-input:hover:not(.disabled) {
    border-color: #b4b8c4;
}

.cascader-input.focused {
    border-color: #667eea;
    box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
}

.cascader-input.disabled {
    background: #f5f5f5;
    cursor: not-allowed;
}

.cascader-placeholder {
    color: #9ca3af;
    font-size: 14px;
    line-height: 1;
}

.cascader-selected-label {
    color: #1a1a2e;
    font-size: 14px;
    font-weight: 500;
    line-height: 1;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}

.cascader-arrow {
    transition: transform 0.3s ease;
    color: #9ca3af;
}

.cascader-arrow.rotated {
    transform: rotate(180deg);
}

.cascader-dropdown-wrapper {
    position: fixed;
    z-index: 1000;
}

.cascader-dropdown {
    background: white;
    border-radius: 12px;
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.12);
    border: 1px solid #e5e7eb;
    max-height: 400px;
    overflow: auto;
    min-width: 200px;
}

.cascader-dropdown-enter-from,
.cascader-dropdown-leave-to {
    opacity: 0;
    transform: translateY(-10px);
}

.cascader-dropdown-enter-active,
.cascader-dropdown-leave-active {
    transition: all 0.3s ease;
}

.cascader-panels {
    display: flex;
}

.cascader-panel {
    min-width: 200px;
    max-width: 250px;
    max-height: 380px;
    overflow-y: auto;
    padding: 8px 0;
    border-right: 1px solid #f0f0f0;
}

.cascader-panel:last-child {
    border-right: none;
}

.cascader-option {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 12px 16px;
    cursor: pointer;
    transition: all 0.2s ease;
    font-size: 14px;
    color: #374151;
    min-height: 44px;
}

.cascader-option:hover {
    background: #f5f7ff;
}

.cascader-option.active {
    background: linear-gradient(135deg, #e6f7ff 0%, #bae7ff 100%);
    color: #1890ff;
    font-weight: 500;
}

.cascader-option.in-path {
    background: #f0f5ff;
}

.option-label {
    flex: 1;
}

.option-arrow {
    color: #9ca3af;
    flex-shrink: 0;
    margin-left: 8px;
}

.cascader-empty {
    padding: 20px;
    text-align: center;
    color: #9ca3af;
    font-size: 14px;
}

/* 滚动条样式 */
.cascader-panel::-webkit-scrollbar {
    width: 6px;
}

.cascader-panel::-webkit-scrollbar-track {
    background: #f1f1f1;
    border-radius: 3px;
}

.cascader-panel::-webkit-scrollbar-thumb {
    background: #d9d9d9;
    border-radius: 3px;
}

.cascader-panel::-webkit-scrollbar-thumb:hover {
    background: #bfbfbf;
}
</style>
