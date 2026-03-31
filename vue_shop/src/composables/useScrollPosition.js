import { onMounted, onActivated, onDeactivated, nextTick, ref } from 'vue'
import { onBeforeRouteLeave, onBeforeRouteEnter } from 'vue-router'

const scrollPositions = new Map()
const pageStates = new Map()

/**
 * 滚动位置保持和页面状态恢复的Composable
 * 实现SPA页面切换时的滚动位置保持功能
 * @param {string} pageKey - 页面唯一标识
 * @param {Object} options - 配置选项
 * @returns {Object} - 滚动控制方法
 */
export function useScrollPosition(pageKey, options = {}) {
    const {
        contentSelector = '.classify-content',
        restoreOnMount = true,
        saveOnLeave = true
    } = options

    const scrollContainer = ref(null)
    const savedState = ref(null)

    const getScrollElement = () => {
        if (scrollContainer.value) {
            return scrollContainer.value
        }
        const el = document.querySelector(contentSelector)
        if (el) {
            scrollContainer.value = el
        }
        return el
    }

    const saveScrollPosition = () => {
        const el = getScrollElement()
        if (el) {
            const position = {
                scrollTop: el.scrollTop,
                scrollLeft: el.scrollLeft
            }
            scrollPositions.set(pageKey, position)
            return position
        }
        return null
    }

    const restoreScrollPosition = async (position = null) => {
        const targetPosition = position || scrollPositions.get(pageKey)
        if (!targetPosition) return false

        await nextTick()
        
        const el = getScrollElement()
        if (el) {
            el.scrollTop = targetPosition.scrollTop || 0
            el.scrollLeft = targetPosition.scrollLeft || 0
            return true
        }
        return false
    }

    const clearScrollPosition = () => {
        scrollPositions.delete(pageKey)
    }

    const savePageState = (state) => {
        pageStates.set(pageKey, {
            ...state,
            timestamp: Date.now()
        })
    }

    const getPageState = () => {
        return pageStates.get(pageKey) || null
    }

    const clearPageState = () => {
        pageStates.delete(pageKey)
    }

    onMounted(() => {
        if (restoreOnMount) {
            restoreScrollPosition()
        }
    })

    onActivated(() => {
        if (restoreOnMount) {
            restoreScrollPosition()
        }
    })

    onDeactivated(() => {
        if (saveOnLeave) {
            saveScrollPosition()
        }
    })

    onBeforeRouteLeave((to, from, next) => {
        if (saveOnLeave) {
            saveScrollPosition()
        }
        next()
    })

    return {
        scrollContainer,
        saveScrollPosition,
        restoreScrollPosition,
        clearScrollPosition,
        savePageState,
        getPageState,
        clearPageState,
        savedState
    }
}

/**
 * 网络请求重试机制的Composable
 * @param {Function} requestFn - 请求函数
 * @param {Object} options - 配置选项
 * @returns {Object} - 请求状态和控制方法
 */
export function useRetryRequest(requestFn, options = {}) {
    const {
        maxRetries = 3,
        retryDelay = 1000,
        exponentialBackoff = true
    } = options

    const loading = ref(false)
    const error = ref(null)
    const retryCount = ref(0)
    const isRetrying = ref(false)

    const execute = async (...args) => {
        loading.value = true
        error.value = null
        retryCount.value = 0

        while (retryCount.value <= maxRetries) {
            try {
                const result = await requestFn(...args)
                loading.value = false
                isRetrying.value = false
                return result
            } catch (err) {
                retryCount.value++
                
                if (retryCount.value > maxRetries) {
                    error.value = err
                    loading.value = false
                    isRetrying.value = false
                    throw err
                }

                isRetrying.value = true
                
                const delay = exponentialBackoff 
                    ? retryDelay * Math.pow(2, retryCount.value - 1)
                    : retryDelay
                
                await new Promise(resolve => setTimeout(resolve, delay))
            }
        }
    }

    const reset = () => {
        loading.value = false
        error.value = null
        retryCount.value = 0
        isRetrying.value = false
    }

    return {
        loading,
        error,
        retryCount,
        isRetrying,
        execute,
        reset
    }
}

/**
 * 防抖函数
 * @param {Function} fn - 需要防抖的函数
 * @param {number} delay - 延迟时间(毫秒)
 * @returns {Function} - 防抖后的函数
 */
export function useDebounce(fn, delay = 300) {
    let timer = null
    
    const debounced = (...args) => {
        if (timer) {
            clearTimeout(timer)
        }
        timer = setTimeout(() => {
            fn(...args)
            timer = null
        }, delay)
    }

    const cancel = () => {
        if (timer) {
            clearTimeout(timer)
            timer = null
        }
    }

    return { debounced, cancel }
}

/**
 * 节流函数
 * @param {Function} fn - 需要节流的函数
 * @param {number} interval - 间隔时间(毫秒)
 * @returns {Function} - 节流后的函数
 */
export function useThrottle(fn, interval = 300) {
    let lastTime = 0
    let timer = null

    const throttled = (...args) => {
        const now = Date.now()
        const remaining = interval - (now - lastTime)

        if (remaining <= 0) {
            if (timer) {
                clearTimeout(timer)
                timer = null
            }
            lastTime = now
            fn(...args)
        } else if (!timer) {
            timer = setTimeout(() => {
                lastTime = Date.now()
                timer = null
                fn(...args)
            }, remaining)
        }
    }

    const cancel = () => {
        if (timer) {
            clearTimeout(timer)
            timer = null
        }
    }

    return { throttled, cancel }
}
