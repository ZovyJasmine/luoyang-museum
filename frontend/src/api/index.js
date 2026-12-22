import { http } from './http'

/* ---------- 公开接口 ---------- */
export const getRelics = (params) => http.get('/relics', { params })
export const getRelic = (id) => http.get(`/relics/${id}`)
export const getRelated = (id) => http.get(`/relics/${id}/related`)
export const getSimilar = (id) => http.get(`/relics/${id}/similar`)
export const getCategories = (type) => http.get('/categories', { params: { type } })
export const getSites = () => http.get('/sites')
export const getFeatured = (limit = 8) => http.get('/relics/featured', { params: { limit } })
export const getDaily = () => http.get('/relics/daily')

export const recognize = (file) => {
  const fd = new FormData()
  fd.append('file', file)
  return http.post('/recognize', fd, {
    headers: { 'Content-Type': 'multipart/form-data' },
    timeout: 60000
  })
}

/* ---------- 后台接口 ---------- */
export const adminLogin = (data) => http.post('/admin/login', data)
export const adminRelics = (params) => http.get('/admin/relics', { params })
export const adminRelic = (id) => http.get(`/admin/relics/${id}`)
export const adminCreateRelic = (data) => http.post('/admin/relics', data)
export const adminUpdateRelic = (id, data) => http.put(`/admin/relics/${id}`, data)
export const adminDeleteRelic = (id) => http.delete(`/admin/relics/${id}`)
export const adminUpdateStatus = (id, status) =>
  http.patch(`/admin/relics/${id}/status`, null, { params: { status } })

export const adminUpload = (file) => {
  const fd = new FormData()
  fd.append('file', file)
  return http.post('/admin/upload', fd, {
    headers: { 'Content-Type': 'multipart/form-data' },
    timeout: 60000
  })
}

export const adminCategories = (type) => http.get('/admin/categories', { params: { type } })
export const adminCreateCategory = (data) => http.post('/admin/categories', data)
export const adminUpdateCategory = (id, data) => http.put(`/admin/categories/${id}`, data)
export const adminDeleteCategory = (id) => http.delete(`/admin/categories/${id}`)

/* ---------- 智能体 ---------- */
export const agentChat = (question, sessionKey) =>
  http.post('/agent/chat', { question, sessionKey }, { timeout: 120000 })

/* ---------- 前台用户 ---------- */
export const userRegister = (data) => http.post('/user/register', data)
export const userLogin = (data) => http.post('/user/login', data)
export const userProfile = () => http.get('/user/profile')
export const myFavorites = (params) => http.get('/user/favorites', { params })
export const addFavorite = (relicId) => http.post(`/user/favorites/${relicId}`)
export const removeFavorite = (relicId) => http.delete(`/user/favorites/${relicId}`)
export const isFavorite = (relicId) => http.get(`/user/favorites/${relicId}/exists`)

export const sendResetCode = (username) => http.post('/user/forgot/send-code', { username })
export const resetPassword = (data) => http.post('/user/forgot/reset', data)

export const agentHistory = (sessionKey) => http.get('/agent/history', { params: { sessionKey } })

export const asrRecognize = (file) => {
  const fd = new FormData()
  fd.append('file', file)
  return http.post('/asr', fd, {
    headers: { 'Content-Type': 'multipart/form-data' },
    timeout: 120000
  })
}
export const nameSuggest = (text) => http.get('/relics/name-suggest', { params: { text } })

/* ---------- 后台用户管理 ---------- */
export const adminUsers = (params) => http.get('/admin/users', { params })
export const adminUserStatus = (id, status) =>
  http.patch(`/admin/users/${id}/status`, null, { params: { status } })
export const adminResetUserPassword = (id) => http.post(`/admin/users/${id}/reset-password`)
export const adminDeleteUser = (id) => http.delete(`/admin/users/${id}`)
export const adminUserStats = () => http.get('/admin/users/stats')
export const adminUserDetail = (id) => http.get(`/admin/users/${id}`)
export const adminUpdateUserRole = (id, role) =>
  http.patch(`/admin/users/${id}/role`, null, { params: { role } })
export const adminUpdateUserProfile = (id, data) => http.patch(`/admin/users/${id}/profile`, data)
export const adminBatchUserStatus = (ids, status) =>
  http.post('/admin/users/batch/status', { ids, status })
export const adminExportUsers = (params) =>
  http.get('/admin/users/export', { params, responseType: 'blob', timeout: 60000 })

/* ---------- 后台：管理员账号 ---------- */
export const adminAccounts = (params) => http.get('/admin/accounts', { params })
export const adminCreateAccount = (data) => http.post('/admin/accounts', data)
export const adminUpdateAccount = (id, data) => http.patch(`/admin/accounts/${id}`, data)
export const adminResetAccountPassword = (id) => http.post(`/admin/accounts/${id}/reset-password`)
export const adminDeleteAccount = (id) => http.delete(`/admin/accounts/${id}`)

/* ---------- 后台：操作日志 ---------- */
export const adminLogs = (params) => http.get('/admin/logs', { params })
export const adminLogOverview = () => http.get('/admin/logs/overview')

export const userBehavior = (data) => http.post('/user/behavior', data)
export const getUserRecommend = (limit = 6) => http.get('/user/recommend', { params: { limit } })
