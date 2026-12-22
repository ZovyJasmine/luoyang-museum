import axios from 'axios'

export const http = axios.create({ baseURL: '/api', timeout: 20000 })

http.interceptors.request.use((config) => {
  // 后台接口用管理员令牌，前台用户接口用普通用户令牌，互不串用
  const url = config.url || ''
  let token = ''
  if (url.startsWith('/admin')) token = localStorage.getItem('admin_token')
  else if (url.startsWith('/user')) token = localStorage.getItem('user_token')
  if (token) config.headers.Authorization = 'Bearer ' + token
  return config
})

http.interceptors.response.use(
  (res) => {
    // 导出 CSV 这类文件下载拿不到 JSON 业务码，直接返回原始 Blob
    if (res.config && res.config.responseType === 'blob') return res.data
    const body = res.data
    if (body && body.code !== undefined && body.code !== 200) {
      return Promise.reject(new Error(body.msg || '请求失败'))
    }
    return body ? body.data : res.data
  },
  (err) => {
    const msg = err.response?.data?.msg || err.message || '网络异常'
    return Promise.reject(new Error(msg))
  }
)
