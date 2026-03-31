<template>
    <div class="editor-container" :class="{ 'is-disabled': disabled }">
        <div class="editor-toolbar" v-if="showToolbar">
            <div class="toolbar-group">
                <button 
                    type="button"
                    class="toolbar-btn" 
                    :class="{ active: editorInstance?.queryCommandState('bold') }"
                    @click="execCommand('bold')"
                    title="粗体"
                    :disabled="disabled"
                >
                    <svg viewBox="0 0 24 24" width="16" height="16" fill="currentColor">
                        <path d="M15.6 10.79c.97-.67 1.65-1.77 1.65-2.79 0-2.26-1.75-4-4-4H7v14h7.04c2.09 0 3.71-1.7 3.71-3.79 0-1.52-.86-2.82-2.15-3.42zM10 6.5h3c.83 0 1.5.67 1.5 1.5s-.67 1.5-1.5 1.5h-3v-3zm3.5 9H10v-3h3.5c.83 0 1.5.67 1.5 1.5s-.67 1.5-1.5 1.5z"/>
                    </svg>
                </button>
                <button 
                    type="button"
                    class="toolbar-btn" 
                    :class="{ active: editorInstance?.queryCommandState('italic') }"
                    @click="execCommand('italic')"
                    title="斜体"
                    :disabled="disabled"
                >
                    <svg viewBox="0 0 24 24" width="16" height="16" fill="currentColor">
                        <path d="M10 4v3h2.21l-3.42 8H6v3h8v-3h-2.21l3.42-8H18V4z"/>
                    </svg>
                </button>
                <button 
                    type="button"
                    class="toolbar-btn" 
                    :class="{ active: editorInstance?.queryCommandState('underline') }"
                    @click="execCommand('underline')"
                    title="下划线"
                    :disabled="disabled"
                >
                    <svg viewBox="0 0 24 24" width="16" height="16" fill="currentColor">
                        <path d="M12 17c3.31 0 6-2.69 6-6V3h-2.5v8c0 1.93-1.57 3.5-3.5 3.5S8.5 12.93 8.5 11V3H6v8c0 3.31 2.69 6 6 6zm-7 2v2h14v-2H5z"/>
                    </svg>
                </button>
                <button 
                    type="button"
                    class="toolbar-btn" 
                    :class="{ active: editorInstance?.queryCommandState('strikethrough') }"
                    @click="execCommand('strikethrough')"
                    title="删除线"
                    :disabled="disabled"
                >
                    <svg viewBox="0 0 24 24" width="16" height="16" fill="currentColor">
                        <path d="M10 19h4v-3h-4v3zM5 4v3h5v3h4V7h5V4H5zM3 14h18v-2H3v2z"/>
                    </svg>
                </button>
            </div>

            <div class="toolbar-divider"></div>

            <div class="toolbar-group">
                <div class="toolbar-dropdown">
                    <button 
                        type="button"
                        class="toolbar-btn dropdown-trigger"
                        @click="toggleDropdown('fontSize')"
                        :disabled="disabled"
                    >
                        <span>{{ currentFontSize || '字号' }}</span>
                        <svg viewBox="0 0 24 24" width="12" height="12" fill="currentColor">
                            <path d="M7 10l5 5 5-5z"/>
                        </svg>
                    </button>
                    <div class="dropdown-menu" v-show="activeDropdown === 'fontSize'">
                        <button 
                            type="button"
                            class="dropdown-item" 
                            v-for="size in fontSizes" 
                            :key="size.value"
                            @click="setFontSize(size.value)"
                        >
                            {{ size.label }}
                        </button>
                    </div>
                </div>
            </div>

            <div class="toolbar-divider"></div>

            <div class="toolbar-group">
                <div class="toolbar-dropdown">
                    <button 
                        type="button"
                        class="toolbar-btn dropdown-trigger"
                        @click="toggleDropdown('foreColor')"
                        :disabled="disabled"
                    >
                        <svg viewBox="0 0 24 24" width="16" height="16" fill="currentColor">
                            <path d="M11 2L5.5 16h2.25l1.12-3h6.25l1.12 3h2.25L13 2h-2zm-1.38 9L12 4.67 14.38 11H9.62z"/>
                        </svg>
                        <span class="color-indicator" :style="{ backgroundColor: currentForeColor || '#000' }"></span>
                    </button>
                    <div class="dropdown-menu color-picker" v-show="activeDropdown === 'foreColor'">
                        <div class="color-grid">
                            <button 
                                type="button"
                                class="color-item" 
                                v-for="color in colors" 
                                :key="color"
                                :style="{ backgroundColor: color }"
                                @click="setForeColor(color)"
                            ></button>
                        </div>
                    </div>
                </div>
                <div class="toolbar-dropdown">
                    <button 
                        type="button"
                        class="toolbar-btn dropdown-trigger"
                        @click="toggleDropdown('hiliteColor')"
                        :disabled="disabled"
                    >
                        <svg viewBox="0 0 24 24" width="16" height="16" fill="currentColor">
                            <path d="M15.24 2.29l6.47 6.47-12.71 12.71-6.47-6.47 12.71-12.71zm-1.41 1.42L5.53 12.01l3.54 3.54 8.3-8.3-3.54-3.54zM2 20h20v2H2z"/>
                        </svg>
                        <span class="color-indicator" :style="{ backgroundColor: currentHiliteColor || 'transparent' }"></span>
                    </button>
                    <div class="dropdown-menu color-picker" v-show="activeDropdown === 'hiliteColor'">
                        <div class="color-grid">
                            <button 
                                type="button"
                                class="color-item" 
                                v-for="color in highlightColors" 
                                :key="color"
                                :style="{ backgroundColor: color }"
                                @click="setHiliteColor(color)"
                            ></button>
                        </div>
                    </div>
                </div>
            </div>

            <div class="toolbar-divider"></div>

            <div class="toolbar-group">
                <button 
                    type="button"
                    class="toolbar-btn" 
                    :class="{ active: editorInstance?.queryCommandState('justifyLeft') }"
                    @click="execCommand('justifyLeft')"
                    title="左对齐"
                    :disabled="disabled"
                >
                    <svg viewBox="0 0 24 24" width="16" height="16" fill="currentColor">
                        <path d="M15 15H3v2h12v-2zm0-8H3v2h12V7zM3 13h18v-2H3v2zm0 8h18v-2H3v2zM3 3v2h18V3H3z"/>
                    </svg>
                </button>
                <button 
                    type="button"
                    class="toolbar-btn" 
                    :class="{ active: editorInstance?.queryCommandState('justifyCenter') }"
                    @click="execCommand('justifyCenter')"
                    title="居中对齐"
                    :disabled="disabled"
                >
                    <svg viewBox="0 0 24 24" width="16" height="16" fill="currentColor">
                        <path d="M7 15v2h10v-2H7zm-4 6h18v-2H3v2zm0-8h18v-2H3v2zm4-6v2h10V7H7zM3 3v2h18V3H3z"/>
                    </svg>
                </button>
                <button 
                    type="button"
                    class="toolbar-btn" 
                    :class="{ active: editorInstance?.queryCommandState('justifyRight') }"
                    @click="execCommand('justifyRight')"
                    title="右对齐"
                    :disabled="disabled"
                >
                    <svg viewBox="0 0 24 24" width="16" height="16" fill="currentColor">
                        <path d="M3 21h18v-2H3v2zm6-4h12v-2H9v2zm-6-4h18v-2H3v2zm6-4h12V7H9v2zM3 3v2h18V3H3z"/>
                    </svg>
                </button>
                <button 
                    type="button"
                    class="toolbar-btn" 
                    :class="{ active: editorInstance?.queryCommandState('justifyFull') }"
                    @click="execCommand('justifyFull')"
                    title="两端对齐"
                    :disabled="disabled"
                >
                    <svg viewBox="0 0 24 24" width="16" height="16" fill="currentColor">
                        <path d="M3 21h18v-2H3v2zm0-4h18v-2H3v2zm0-4h18v-2H3v2zm0-4h18V7H3v2zm0-6v2h18V3H3z"/>
                    </svg>
                </button>
            </div>

            <div class="toolbar-divider"></div>

            <div class="toolbar-group">
                <button 
                    type="button"
                    class="toolbar-btn" 
                    :class="{ active: editorInstance?.queryCommandState('insertUnorderedList') }"
                    @click="execCommand('insertUnorderedList')"
                    title="无序列表"
                    :disabled="disabled"
                >
                    <svg viewBox="0 0 24 24" width="16" height="16" fill="currentColor">
                        <path d="M4 10.5c-.83 0-1.5.67-1.5 1.5s.67 1.5 1.5 1.5 1.5-.67 1.5-1.5-.67-1.5-1.5-1.5zm0-6c-.83 0-1.5.67-1.5 1.5S3.17 7.5 4 7.5 5.5 6.83 5.5 6 4.83 4.5 4 4.5zm0 12c-.83 0-1.5.68-1.5 1.5s.68 1.5 1.5 1.5 1.5-.68 1.5-1.5-.67-1.5-1.5-1.5zM7 19h14v-2H7v2zm0-6h14v-2H7v2zm0-8v2h14V5H7z"/>
                    </svg>
                </button>
                <button 
                    type="button"
                    class="toolbar-btn" 
                    :class="{ active: editorInstance?.queryCommandState('insertOrderedList') }"
                    @click="execCommand('insertOrderedList')"
                    title="有序列表"
                    :disabled="disabled"
                >
                    <svg viewBox="0 0 24 24" width="16" height="16" fill="currentColor">
                        <path d="M2 17h2v.5H3v1h1v.5H2v1h3v-4H2v1zm1-9h1V4H2v1h1v3zm-1 3h1.8L2 13.1v.9h3v-1H3.2L5 10.9V10H2v1zm5-6v2h14V5H7zm0 14h14v-2H7v2zm0-6h14v-2H7v2z"/>
                    </svg>
                </button>
            </div>

            <div class="toolbar-divider"></div>

            <div class="toolbar-group">
                <button 
                    type="button"
                    class="toolbar-btn" 
                    @click="insertLink"
                    title="插入链接"
                    :disabled="disabled"
                >
                    <svg viewBox="0 0 24 24" width="16" height="16" fill="currentColor">
                        <path d="M3.9 12c0-1.71 1.39-3.1 3.1-3.1h4V7H7c-2.76 0-5 2.24-5 5s2.24 5 5 5h4v-1.9H7c-1.71 0-3.1-1.39-3.1-3.1zM8 13h8v-2H8v2zm9-6h-4v1.9h4c1.71 0 3.1 1.39 3.1 3.1s-1.39 3.1-3.1 3.1h-4V17h4c2.76 0 5-2.24 5-5s-2.24-5-5-5z"/>
                    </svg>
                </button>
                <button 
                    type="button"
                    class="toolbar-btn" 
                    @click="insertImage"
                    title="插入图片"
                    :disabled="disabled"
                >
                    <svg viewBox="0 0 24 24" width="16" height="16" fill="currentColor">
                        <path d="M21 19V5c0-1.1-.9-2-2-2H5c-1.1 0-2 .9-2 2v14c0 1.1.9 2 2 2h14c1.1 0 2-.9 2-2zM8.5 13.5l2.5 3.01L14.5 12l4.5 6H5l3.5-4.5z"/>
                    </svg>
                </button>
                <button 
                    type="button"
                    class="toolbar-btn" 
                    @click="insertTable"
                    title="插入表格"
                    :disabled="disabled"
                >
                    <svg viewBox="0 0 24 24" width="16" height="16" fill="currentColor">
                        <path d="M20 3H5c-1.1 0-2 .9-2 2v14c0 1.1.9 2 2 2h15c1.1 0 2-.9 2-2V5c0-1.1-.9-2-2-2zM10 17H5v-2h5v2zm0-4H5v-2h5v2zm0-4H5V7h5v2zm9 8h-5v-2h5v2zm0-4h-5v-2h5v2zm0-4h-5V7h5v2z"/>
                    </svg>
                </button>
            </div>

            <div class="toolbar-divider"></div>

            <div class="toolbar-group">
                <button 
                    type="button"
                    class="toolbar-btn" 
                    @click="execCommand('removeFormat')"
                    title="清除格式"
                    :disabled="disabled"
                >
                    <svg viewBox="0 0 24 24" width="16" height="16" fill="currentColor">
                        <path d="M3.27 5L2 6.27l6.97 6.97L6.5 19h3l1.57-3.66L16.73 21 18 19.73 3.55 5.27 3.27 5zM6 5v.18L8.82 8h2.4l-.72 1.68 2.1 2.1L14.21 8H20V5H6z"/>
                    </svg>
                </button>
            </div>
        </div>

        <div class="editor-content-wrapper">
            <Editor
                ref="editorRef"
                v-model="content"
                api-key="t2wi4g1qaejwl7q4s3s4v9i1qvm0y9epvz93pzo1vjt214m5"
                :init="editorConfig"
                :disabled="disabled"
                @init="handleEditorInit"
                @change="handleEditorChange"
                @blur="handleEditorBlur"
                @focus="handleEditorFocus"
            />
        </div>

        <div class="editor-footer" v-if="showWordCount">
            <span class="word-count">
                字数统计：{{ wordCount }} 字
            </span>
            <span class="char-count">
                字符数：{{ charCount }}
            </span>
        </div>

        <input 
            type="file" 
            ref="imageInputRef" 
            accept="image/*" 
            style="display: none"
            @change="handleImageSelect"
        />

        <div class="link-dialog" v-if="showLinkDialog">
            <div class="dialog-overlay" @click="closeLinkDialog"></div>
            <div class="dialog-content">
                <div class="dialog-header">
                    <span>插入链接</span>
                    <button type="button" class="dialog-close" @click="closeLinkDialog">×</button>
                </div>
                <div class="dialog-body">
                    <div class="form-group">
                        <label>链接地址</label>
                        <input 
                            type="url" 
                            v-model="linkUrl" 
                            placeholder="请输入链接地址"
                            @keyup.enter="confirmInsertLink"
                        />
                    </div>
                    <div class="form-group">
                        <label>链接文本</label>
                        <input 
                            type="text" 
                            v-model="linkText" 
                            placeholder="请输入链接文本（可选）"
                        />
                    </div>
                    <div class="form-group">
                        <label class="checkbox-label">
                            <input type="checkbox" v-model="linkNewTab" />
                            <span>在新窗口打开</span>
                        </label>
                    </div>
                </div>
                <div class="dialog-footer">
                    <button type="button" class="btn btn-default" @click="closeLinkDialog">取消</button>
                    <button type="button" class="btn btn-primary" @click="confirmInsertLink">确定</button>
                </div>
            </div>
        </div>

        <div class="table-dialog" v-if="showTableDialog">
            <div class="dialog-overlay" @click="closeTableDialog"></div>
            <div class="dialog-content">
                <div class="dialog-header">
                    <span>插入表格</span>
                    <button type="button" class="dialog-close" @click="closeTableDialog">×</button>
                </div>
                <div class="dialog-body">
                    <div class="form-row">
                        <div class="form-group">
                            <label>行数</label>
                            <input type="number" v-model.number="tableRows" min="1" max="20" />
                        </div>
                        <div class="form-group">
                            <label>列数</label>
                            <input type="number" v-model.number="tableCols" min="1" max="10" />
                        </div>
                    </div>
                    <div class="form-group">
                        <label>表格宽度</label>
                        <input type="text" v-model="tableWidth" placeholder="例如：100% 或 500px" />
                    </div>
                    <div class="form-group">
                        <label class="checkbox-label">
                            <input type="checkbox" v-model="tableBorder" />
                            <span>显示边框</span>
                        </label>
                    </div>
                </div>
                <div class="dialog-footer">
                    <button type="button" class="btn btn-default" @click="closeTableDialog">取消</button>
                    <button type="button" class="btn btn-primary" @click="confirmInsertTable">确定</button>
                </div>
            </div>
        </div>

        <div class="image-dialog" v-if="showImageDialog">
            <div class="dialog-overlay" @click="closeImageDialog"></div>
            <div class="dialog-content">
                <div class="dialog-header">
                    <span>图片设置</span>
                    <button type="button" class="dialog-close" @click="closeImageDialog">×</button>
                </div>
                <div class="dialog-body">
                    <div class="image-preview" v-if="imagePreviewUrl">
                        <img :src="imagePreviewUrl" alt="预览" />
                    </div>
                    <div class="form-group">
                        <label>图片描述（Alt）</label>
                        <input 
                            type="text" 
                            v-model="imageAlt" 
                            placeholder="请输入图片描述"
                        />
                    </div>
                    <div class="form-group">
                        <label>图片宽度</label>
                        <input 
                            type="text" 
                            v-model="imageWidth" 
                            placeholder="例如：100% 或 300px"
                        />
                    </div>
                    <div class="form-group">
                        <label>对齐方式</label>
                        <select v-model="imageAlign">
                            <option value="">默认</option>
                            <option value="left">左对齐</option>
                            <option value="center">居中</option>
                            <option value="right">右对齐</option>
                        </select>
                    </div>
                </div>
                <div class="dialog-footer">
                    <button type="button" class="btn btn-default" @click="closeImageDialog">取消</button>
                    <button type="button" class="btn btn-primary" @click="confirmInsertImage">确定</button>
                </div>
            </div>
        </div>
    </div>
</template>

<script setup>
/**
 * TinyMCE 富文本编辑器组件
 * 支持图片上传、链接插入、表格插入等功能
 * 支持自定义工具栏和配置
 * 
 * 使用方式：
 * <EditorComponent v-model="content" />
 */
import { ref, computed, watch, onMounted, onUnmounted } from 'vue'
import Editor from '@tinymce/tinymce-vue'
import { uploadEditorImage } from '@/api/index'
import base from '@/api/base'

const props = defineProps({
    /**
     * 编辑器内容（v-model）
     */
    modelValue: {
        type: String,
        default: ''
    },
    /**
     * 占位符
     */
    placeholder: {
        type: String,
        default: '请输入内容...'
    },
    /**
     * 编辑器高度
     */
    height: {
        type: [Number, String],
        default: 400
    },
    /**
     * 最小高度
     */
    minHeight: {
        type: [Number, String],
        default: 200
    },
    /**
     * 最大高度
     */
    maxHeight: {
        type: [Number, String],
        default: 800
    },
    /**
     * 是否禁用
     */
    disabled: {
        type: Boolean,
        default: false
    },
    /**
     * 是否显示工具栏
     */
    showToolbar: {
        type: Boolean,
        default: true
    },
    /**
     * 是否显示字数统计
     */
    showWordCount: {
        type: Boolean,
        default: true
    },
    /**
     * 图片上传接口地址
     */
    uploadUrl: {
        type: String,
        default: ''
    },
    /**
     * 图片上传请求头
     */
    uploadHeaders: {
        type: Object,
        default: () => ({})
    },
    /**
     * 自定义图片上传函数
     * @param {File} file - 上传的图片文件
     * @returns {Promise<string>} - 返回图片URL
     */
    customUpload: {
        type: Function,
        default: null
    },
    /**
     * 最大图片大小（MB）
     */
    maxImageSize: {
        type: Number,
        default: 5
    },
    /**
     * 允许的图片类型
     */
    allowedImageTypes: {
        type: Array,
        default: () => ['image/jpeg', 'image/png', 'image/gif', 'image/webp']
    },
    /**
     * 额外的编辑器配置
     */
    options: {
        type: Object,
        default: () => ({})
    }
})

const emit = defineEmits([
    'update:modelValue',
    'change',
    'blur',
    'focus',
    'image-upload',
    'image-upload-success',
    'image-upload-error',
    'ready'
])

const editorRef = ref(null)
const editorInstance = ref(null)
const content = ref(props.modelValue)
const imageInputRef = ref(null)

const activeDropdown = ref(null)
const currentFontSize = ref('')
const currentForeColor = ref('#000000')
const currentHiliteColor = ref('transparent')

const showLinkDialog = ref(false)
const linkUrl = ref('')
const linkText = ref('')
const linkNewTab = ref(true)

const showTableDialog = ref(false)
const tableRows = ref(3)
const tableCols = ref(3)
const tableWidth = ref('100%')
const tableBorder = ref(true)

const showImageDialog = ref(false)
const imagePreviewUrl = ref('')
const imageAlt = ref('')
const imageWidth = ref('')
const imageAlign = ref('')
const selectedImageFile = ref(null)

const fontSizes = [
    { label: '12px', value: '12px' },
    { label: '14px', value: '14px' },
    { label: '16px', value: '16px' },
    { label: '18px', value: '18px' },
    { label: '20px', value: '20px' },
    { label: '24px', value: '24px' },
    { label: '28px', value: '28px' },
    { label: '32px', value: '32px' },
    { label: '36px', value: '36px' },
    { label: '48px', value: '48px' }
]

const colors = [
    '#000000', '#434343', '#666666', '#999999', '#b7b7b7', '#cccccc', '#d9d9d9', '#efefef', '#f3f3f3', '#ffffff',
    '#980000', '#ff0000', '#ff9900', '#ffff00', '#00ff00', '#00ffff', '#4a86e8', '#0000ff', '#9900ff', '#ff00ff',
    '#e6b8af', '#f4cccc', '#fce5cd', '#fff2cc', '#d9ead3', '#d0e0e3', '#c9daf8', '#cfe2f3', '#d9d2e9', '#ead1dc',
    '#dd7e6b', '#ea9999', '#f9cb9c', '#ffe599', '#b6d7a8', '#a2c4c9', '#a4c2f4', '#9fc5f8', '#b4a7d6', '#d5a6bd',
    '#cc4125', '#e06666', '#f6b26b', '#ffd966', '#93c47d', '#76a5af', '#6d9eeb', '#6fa8dc', '#8e7cc3', '#c27ba0',
    '#a61c00', '#cc0000', '#e69138', '#f1c232', '#6aa84f', '#45818e', '#3c78d8', '#3d85c6', '#674ea7', '#a64d79',
    '#85200c', '#990000', '#b45f06', '#bf9000', '#38761d', '#134f5c', '#1155cc', '#0b5394', '#351c75', '#741b47',
    '#5b0f00', '#660000', '#783f04', '#7f6000', '#274e13', '#0c343d', '#1c4587', '#073763', '#20124d', '#4c1130'
]

const highlightColors = [
    'transparent', '#f4cccc', '#fce5cd', '#fff2cc', '#d9ead3', '#d0e0e3', '#c9daf8', '#cfe2f3', '#d9d2e9', '#ead1dc',
    '#ea9999', '#f9cb9c', '#ffe599', '#b6d7a8', '#a2c4c9', '#a4c2f4', '#9fc5f8', '#b4a7d6', '#d5a6bd', '#e6b8af',
    '#e06666', '#f6b26b', '#ffd966', '#93c47d', '#76a5af', '#6d9eeb', '#6fa8dc', '#8e7cc3', '#c27ba0', '#dd7e6b',
    '#cc0000', '#e69138', '#f1c232', '#6aa84f', '#45818e', '#3c78d8', '#3d85c6', '#674ea7', '#a64d79', '#cc4125'
]

const wordCount = computed(() => {
    if (!content.value) return 0
    const text = content.value.replace(/<[^>]*>/g, '').replace(/&nbsp;/g, ' ').replace(/\s/g, '')
    return text.length
})

const charCount = computed(() => {
    if (!content.value) return 0
    return content.value.length
})

const editorConfig = computed(() => {
    const height = typeof props.height === 'number' ? `${props.height}px` : props.height
    const minHeight = typeof props.minHeight === 'number' ? `${props.minHeight}px` : props.minHeight
    const maxHeight = typeof props.maxHeight === 'number' ? `${props.maxHeight}px` : props.maxHeight

    return {
        language: 'zh_CN',
        language_url: '/tinymce/langs/zh_CN.js',
        skin: 'oxide',
        skin_url: '/tinymce/skins/ui/oxide',
        content_css: '/tinymce/skins/content/default/content.css',
        height,
        min_height: minHeight,
        max_height: maxHeight,
        placeholder: props.placeholder,
        menubar: false,
        statusbar: false,
        branding: false,
        promotion: false,
        resize: true,
        browser_spellcheck: true,
        contextmenu: false,
        z_index: 1500,
        plugins: [
            'autoresize',
            'autolink',
            'lists',
            'link',
            'image',
            'charmap',
            'preview',
            'anchor',
            'searchreplace',
            'visualblocks',
            'code',
            'fullscreen',
            'insertdatetime',
            'media',
            'table',
            'help',
            'wordcount',
            'emoticons',
            'codesample',
            'quickbars'
        ],
        toolbar: false,
        quickbars_selection_toolbar: false,
        quickbars_insert_toolbar: false,
        autoresize_bottom_margin: 20,
        autoresize_on_init: true,
        paste_data_images: true,
        images_upload_handler: handleImageUpload,
        file_picker_types: 'image',
        link_default_target: '_blank',
        link_assume_external_targets: true,
        link_context_toolbar: true,
        image_advtab: true,
        image_caption: true,
        image_dimensions: true,
        table_default_styles: {
            width: '100%',
            borderCollapse: 'collapse'
        },
        table_default_attributes: {
            border: '1'
        },
        content_style: `
            body { 
                font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, 'Fira Sans', 'Droid Sans', 'Helvetica Neue', sans-serif;
                font-size: 14px;
                line-height: 1.6;
                color: #333;
                padding: 16px;
            }
            p { margin: 0 0 1em 0; }
            img { max-width: 100%; height: auto; }
            table { border-collapse: collapse; width: 100%; margin: 1em 0; }
            table td, table th { border: 1px solid #ddd; padding: 8px; }
            table th { background-color: #f5f5f5; }
            a { color: #1890ff; text-decoration: none; }
            a:hover { text-decoration: underline; }
            pre { background: #f5f5f5; padding: 12px; border-radius: 4px; overflow-x: auto; }
            code { background: #f5f5f5; padding: 2px 6px; border-radius: 3px; }
            blockquote { border-left: 4px solid #ddd; margin: 1em 0; padding-left: 1em; color: #666; }
            ul, ol { padding-left: 2em; }
        `,
        ...props.options
    }
})

const handleEditorInit = (evt, editor) => {
    editorInstance.value = editor
    emit('ready', editor)
}

const handleEditorChange = () => {
    emit('update:modelValue', content.value)
    emit('change', content.value)
}

const handleEditorBlur = () => {
    emit('blur', content.value)
}

const handleEditorFocus = () => {
    emit('focus', content.value)
}

const execCommand = (command, value = null) => {
    if (!editorInstance.value || props.disabled) return
    editorInstance.value.execCommand(command, false, value)
    editorInstance.value.focus()
}

const toggleDropdown = (dropdown) => {
    activeDropdown.value = activeDropdown.value === dropdown ? null : dropdown
}

const setFontSize = (size) => {
    execCommand('fontSize', '7')
    const selection = editorInstance.value.selection
    const node = selection.getNode()
    if (node) {
        const fontElements = editorInstance.value.dom.select('font[size="7"]')
        fontElements.forEach(el => {
            el.removeAttribute('size')
            el.style.fontSize = size
        })
    }
    currentFontSize.value = size
    activeDropdown.value = null
}

const setForeColor = (color) => {
    execCommand('foreColor', color)
    currentForeColor.value = color
    activeDropdown.value = null
}

const setHiliteColor = (color) => {
    execCommand('hiliteColor', color)
    currentHiliteColor.value = color
    activeDropdown.value = null
}

const insertLink = () => {
    if (!editorInstance.value || props.disabled) return
    
    const selection = editorInstance.value.selection
    const selectedText = selection.getContent({ format: 'text' })
    
    linkUrl.value = ''
    linkText.value = selectedText
    linkNewTab.value = true
    showLinkDialog.value = true
}

const closeLinkDialog = () => {
    showLinkDialog.value = false
    linkUrl.value = ''
    linkText.value = ''
}

const confirmInsertLink = () => {
    if (!linkUrl.value) {
        closeLinkDialog()
        return
    }

    const target = linkNewTab.value ? ' target="_blank"' : ''
    const text = linkText.value || linkUrl.value
    const html = `<a href="${linkUrl.value}"${target}>${text}</a>`
    
    editorInstance.value.insertContent(html)
    closeLinkDialog()
}

const insertImage = () => {
    if (!editorInstance.value || props.disabled) return
    imageInputRef.value?.click()
}

const handleImageSelect = async (event) => {
    const file = event.target.files?.[0]
    if (!file) return

    if (!props.allowedImageTypes.includes(file.type)) {
        alert('不支持的图片格式')
        return
    }

    if (file.size > props.maxImageSize * 1024 * 1024) {
        alert(`图片大小不能超过 ${props.maxImageSize}MB`)
        return
    }

    selectedImageFile.value = file
    imagePreviewUrl.value = URL.createObjectURL(file)
    imageAlt.value = ''
    imageWidth.value = ''
    imageAlign.value = ''
    showImageDialog.value = true

    event.target.value = ''
}

const closeImageDialog = () => {
    showImageDialog.value = false
    if (imagePreviewUrl.value) {
        URL.revokeObjectURL(imagePreviewUrl.value)
    }
    imagePreviewUrl.value = ''
    imageAlt.value = ''
    imageWidth.value = ''
    imageAlign.value = ''
    selectedImageFile.value = null
}

const confirmInsertImage = async () => {
    if (!selectedImageFile.value) {
        closeImageDialog()
        return
    }

    try {
        let imageUrl = ''

        if (props.customUpload) {
            imageUrl = await props.customUpload(selectedImageFile.value)
        } else {
            const result = await uploadEditorImage(selectedImageFile.value)
            if (result && result.url) {
                imageUrl = base.baseURL + result.url
            } else {
                throw new Error('图片上传失败：未返回图片URL')
            }
        }

        let style = ''
        if (imageWidth.value) {
            style += `width: ${imageWidth.value};`
        }
        
        let alignStyle = ''
        if (imageAlign.value === 'center') {
            alignStyle = 'display: block; margin: 0 auto;'
        } else if (imageAlign.value === 'left') {
            alignStyle = 'float: left; margin-right: 10px;'
        } else if (imageAlign.value === 'right') {
            alignStyle = 'float: right; margin-left: 10px;'
        }

        const html = `<img src="${imageUrl}" alt="${imageAlt.value}" style="${style}${alignStyle}" />`
        editorInstance.value.insertContent(html)

        emit('image-upload-success', { url: imageUrl, file: selectedImageFile.value })
        closeImageDialog()
    } catch (error) {
        console.error('图片上传失败:', error)
        emit('image-upload-error', error)
        alert('图片上传失败')
    }
}

const handleImageUpload = async (blobInfo, progress) => {
    const file = blobInfo.blob()

    if (!props.allowedImageTypes.includes(file.type)) {
        throw new Error('不支持的图片格式')
    }

    if (file.size > props.maxImageSize * 1024 * 1024) {
        throw new Error(`图片大小不能超过 ${props.maxImageSize}MB`)
    }

    emit('image-upload', { file, progress })

    try {
        let imageUrl = ''

        if (props.customUpload) {
            imageUrl = await props.customUpload(file)
        } else {
            const result = await uploadEditorImage(file)
            if (result && result.url) {
                imageUrl = base.baseURL + result.url
            } else {
                throw new Error('图片上传失败：未返回图片URL')
            }
        }

        emit('image-upload-success', { url: imageUrl, file })
        return imageUrl
    } catch (error) {
        emit('image-upload-error', error)
        throw error
    }
}

const insertTable = () => {
    if (!editorInstance.value || props.disabled) return
    
    tableRows.value = 3
    tableCols.value = 3
    tableWidth.value = '100%'
    tableBorder.value = true
    showTableDialog.value = true
}

const closeTableDialog = () => {
    showTableDialog.value = false
}

const confirmInsertTable = () => {
    const rows = Math.max(1, Math.min(20, tableRows.value))
    const cols = Math.max(1, Math.min(10, tableCols.value))
    
    let html = `<table style="width: ${tableWidth.value}; border-collapse: collapse;">`
    
    for (let i = 0; i < rows; i++) {
        html += '<tr>'
        for (let j = 0; j < cols; j++) {
            if (i === 0) {
                html += `<th style="border: ${tableBorder.value ? '1px solid #ddd' : 'none'}; padding: 8px; background: #f5f5f5;">标题</th>`
            } else {
                html += `<td style="border: ${tableBorder.value ? '1px solid #ddd' : 'none'}; padding: 8px;">内容</td>`
            }
        }
        html += '</tr>'
    }
    
    html += '</table><p></p>'
    
    editorInstance.value.insertContent(html)
    closeTableDialog()
}

const handleClickOutside = (event) => {
    if (!event.target.closest('.toolbar-dropdown')) {
        activeDropdown.value = null
    }
}

watch(() => props.modelValue, (newVal) => {
    if (newVal !== content.value) {
        content.value = newVal
    }
})

onMounted(() => {
    document.addEventListener('click', handleClickOutside)
})

onUnmounted(() => {
    document.removeEventListener('click', handleClickOutside)
    if (imagePreviewUrl.value) {
        URL.revokeObjectURL(imagePreviewUrl.value)
    }
})

defineExpose({
    getEditor: () => editorInstance.value,
    getContent: () => content.value,
    setContent: (val) => {
        content.value = val
    },
    focus: () => editorInstance.value?.focus(),
    blur: () => editorInstance.value?.blur(),
    execCommand
})
</script>

<style scoped>
.editor-container {
    border: 2px solid #e5e7eb;
    border-radius: 12px;
    overflow: hidden;
    background: #fff;
    transition: all 0.3s ease;
}

.editor-container:hover:not(.is-disabled) {
    border-color: #b4b8c4;
}

.editor-container:focus-within {
    border-color: #667eea;
    box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
}

.editor-container.is-disabled {
    background: #f5f5f5;
    cursor: not-allowed;
    opacity: 0.7;
}

.editor-toolbar {
    display: flex;
    align-items: center;
    flex-wrap: wrap;
    padding: 8px 12px;
    background: linear-gradient(135deg, #fafafa 0%, #f5f5f5 100%);
    border-bottom: 1px solid #e5e7eb;
    gap: 4px;
}

.toolbar-group {
    display: flex;
    align-items: center;
    gap: 2px;
}

.toolbar-btn {
    display: flex;
    align-items: center;
    justify-content: center;
    width: 32px;
    height: 32px;
    padding: 0;
    border: none;
    background: transparent;
    border-radius: 6px;
    cursor: pointer;
    color: #374151;
    transition: all 0.2s ease;
}

.toolbar-btn:hover:not(:disabled) {
    background: #e5e7eb;
    color: #1f2937;
}

.toolbar-btn.active {
    background: #dbeafe;
    color: #2563eb;
}

.toolbar-btn:disabled {
    opacity: 0.5;
    cursor: not-allowed;
}

.toolbar-divider {
    width: 1px;
    height: 24px;
    background: #d1d5db;
    margin: 0 8px;
}

.toolbar-dropdown {
    position: relative;
}

.dropdown-trigger {
    width: auto;
    padding: 0 8px;
    gap: 4px;
}

.dropdown-menu {
    position: absolute;
    top: 100%;
    left: 0;
    z-index: 100;
    min-width: 120px;
    margin-top: 4px;
    padding: 4px 0;
    background: #fff;
    border-radius: 8px;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
    border: 1px solid #e5e7eb;
}

.dropdown-item {
    display: block;
    width: 100%;
    padding: 8px 16px;
    border: none;
    background: transparent;
    text-align: left;
    cursor: pointer;
    color: #374151;
    font-size: 14px;
    transition: background 0.2s;
}

.dropdown-item:hover {
    background: #f3f4f6;
}

.color-picker {
    padding: 8px;
}

.color-grid {
    display: grid;
    grid-template-columns: repeat(10, 1fr);
    gap: 2px;
}

.color-item {
    width: 20px;
    height: 20px;
    padding: 0;
    border: 1px solid #d1d5db;
    border-radius: 2px;
    cursor: pointer;
    transition: transform 0.2s;
}

.color-item:hover {
    transform: scale(1.2);
    border-color: #374151;
}

.color-indicator {
    width: 12px;
    height: 12px;
    border-radius: 2px;
    border: 1px solid #d1d5db;
}

.editor-content-wrapper {
    min-height: 200px;
}

.editor-content-wrapper :deep(.tox-tinymce) {
    border: none !important;
}

.editor-content-wrapper :deep(.tox-edit-area) {
    padding: 0;
}

.editor-content-wrapper :deep(.tox-edit-area__iframe) {
    background: #fff;
}

.editor-footer {
    display: flex;
    justify-content: flex-end;
    gap: 16px;
    padding: 8px 16px;
    background: #fafafa;
    border-top: 1px solid #e5e7eb;
    font-size: 12px;
    color: #6b7280;
}

.link-dialog,
.table-dialog,
.image-dialog {
    position: fixed;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    z-index: 2000;
    display: flex;
    align-items: center;
    justify-content: center;
}

.dialog-overlay {
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background: rgba(0, 0, 0, 0.5);
}

.dialog-content {
    position: relative;
    width: 400px;
    max-width: 90vw;
    background: #fff;
    border-radius: 12px;
    box-shadow: 0 8px 32px rgba(0, 0, 0, 0.2);
    overflow: hidden;
}

.dialog-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 16px 20px;
    border-bottom: 1px solid #e5e7eb;
    font-size: 16px;
    font-weight: 600;
    color: #1f2937;
}

.dialog-close {
    width: 28px;
    height: 28px;
    padding: 0;
    border: none;
    background: transparent;
    font-size: 20px;
    color: #6b7280;
    cursor: pointer;
    border-radius: 4px;
    transition: all 0.2s;
}

.dialog-close:hover {
    background: #f3f4f6;
    color: #1f2937;
}

.dialog-body {
    padding: 20px;
}

.form-group {
    margin-bottom: 16px;
}

.form-group:last-child {
    margin-bottom: 0;
}

.form-group label {
    display: block;
    margin-bottom: 6px;
    font-size: 14px;
    font-weight: 500;
    color: #374151;
}

.form-group input,
.form-group select {
    width: 100%;
    padding: 10px 12px;
    border: 1px solid #d1d5db;
    border-radius: 6px;
    font-size: 14px;
    color: #1f2937;
    transition: all 0.2s;
    box-sizing: border-box;
}

.form-group input:focus,
.form-group select:focus {
    outline: none;
    border-color: #667eea;
    box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
}

.form-row {
    display: flex;
    gap: 16px;
}

.form-row .form-group {
    flex: 1;
}

.checkbox-label {
    display: flex;
    align-items: center;
    gap: 8px;
    cursor: pointer;
}

.checkbox-label input[type="checkbox"] {
    width: 16px;
    height: 16px;
    cursor: pointer;
}

.dialog-footer {
    display: flex;
    justify-content: flex-end;
    gap: 12px;
    padding: 16px 20px;
    border-top: 1px solid #e5e7eb;
    background: #fafafa;
}

.btn {
    padding: 8px 20px;
    border: none;
    border-radius: 6px;
    font-size: 14px;
    font-weight: 500;
    cursor: pointer;
    transition: all 0.2s;
}

.btn-default {
    background: #f3f4f6;
    color: #374151;
}

.btn-default:hover {
    background: #e5e7eb;
}

.btn-primary {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: #fff;
}

.btn-primary:hover {
    opacity: 0.9;
}

.image-preview {
    margin-bottom: 16px;
    text-align: center;
}

.image-preview img {
    max-width: 100%;
    max-height: 200px;
    border-radius: 8px;
    object-fit: contain;
}
</style>
