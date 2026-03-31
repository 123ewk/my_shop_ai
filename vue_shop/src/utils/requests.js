import axios from 'axios'

// 创建 axios 实例
const service = axios.create({
    baseURL: 'http://127.0.0.1:5000',
    timeout: 15000,
    headers: {
        'Content-Type': 'application/json'
    }
})

// 请求拦截器
service.interceptors.request.use(
    config => {
        const token = localStorage.getItem('token')
        if (token && !config.url.includes('/login')) {
            config.headers['Authorization'] = `Bearer ${token}`
            config.headers['token'] = token
        }
        return config
    },
    error => {
        console.error('请求错误：', error)
        return Promise.reject(error)
    }
)

// 响应拦截器
service.interceptors.response.use(
    response => {
        const res = response.data
        
        if (Array.isArray(res)) {
            return { status: 200, data: res }
        } else if (res && typeof res === 'object') {
            if (res.status === 200 || res.status === '200' || res.status === 201 || res.status === '201') {
                return res
            } else if (res.classify_list || res.goods_list || res.attribute_list) {
                return res
            } else if (res.message || res.msg) {
                if (res.status && res.status >= 200 && res.status < 300) {
                    return res
                }
                const errorMsg = res.message || res.msg || '请求失败'
                console.error('响应错误：', errorMsg)
                return Promise.reject(new Error(errorMsg))
            } else {
                return res
            }
        } else {
            return { status: 200, data: res }
        }
    },
    error => {
        console.error('响应错误：', error)
        
        // 处理 HTTP 错误状态码
        if (error.response) {
            switch (error.response.status) {
                case 400:
                    error.message = error.response.data.msg || '请求参数错误'
                    break
                case 401:
                    // 检查是否是登录请求，如果不是登录请求才跳转到登录页
                    if (!error.config || !error.config.url.includes('/login')) {
                        error.message = '未授权，请登录'
                        localStorage.removeItem('token')
                        window.location.href = '/#/login'
                    } else {
                        // 如果是登录请求的 401，只返回错误信息
                        error.message = error.response.data.msg || '用户名或密码错误'
                    }
                    break
                case 403:
                    error.message = error.response.data.message || error.response.data.msg || '权限不足，禁止执行该操作'
                    break
                case 404:
                    error.message = '请求资源不存在'
                    break
                case 500:
                    error.message = '服务器错误'
                    break
                default:
                    error.message = error.response.data.msg || '未知错误'
            }
        } else if (error.request) {
            // 请求已发出但没有收到响应（网络错误、跨域等）
            error.message = '网络错误，请检查网络连接'
            error.isNetworkError = true
        } else {
            // 请求配置错误
            error.message = '请求配置错误'
        }
        
        return Promise.reject(error)
    }
)

// 统一的请求方法
export const http = {
    get(url, params = {}) {
        return service({
            method: 'get',
            url,
            params
        })
    },
    
    post(url, data = {}) {
        return service({
            method: 'post',
            url,
            data
        })
    },
    
    put(url, data = {}) {
        return service({
            method: 'put',
            url,
            data
        })
    },
    
    delete(url, params = {}, data = {}) {
        const config = {
            method: 'delete',
            url
        }
        if (Object.keys(params).length > 0) {
            config.params = params
        }
        if (Object.keys(data).length > 0) {
            config.data = data
        }
        return service(config)
    },
    
    patch(url, data = {}) {
        return service({
            method: 'patch',
            url,
            data
        })
    }
}

export default service