/* eslint-disable 禁止使用 console */

import { register } from 'register-service-worker'

if (process.env.NODE_ENV === 'production') {
  register(`${process.env.BASE_URL}service-worker.js`, {
    ready () {
      console.log(
        '应用正通过 service worker 从缓存提供服务。\n' +
        '更多详情，请访问 https://goo.gl/AFskqB'
      )
    },
    registered () {
      console.log('Service worker 已注册。')
    },
    cached () {
      console.log('内容已缓存，供离线使用。')
    },
    updatefound () {
      console.log('正在下载新内容。')
    },
    updated () {
      console.log('新内容可用，请刷新。')
    },
    offline () {
      console.log('未找到网络连接。应用正在离线模式下运行。')
    },
    error (error) {
      console.error('Service worker 注册期间出错：', error)
    }
  })
}
