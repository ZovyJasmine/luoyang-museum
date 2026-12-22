import os
R = r"D:\毕业设计\frontend\src"

# 1) 用户状态
os.makedirs(os.path.join(R, "stores"), exist_ok=True)
open(os.path.join(R, "stores", "user.js"), "w", encoding="utf-8", newline="").write("""import { reactive } from 'vue'

/**
 * 前台登录状态。没有引入 Pinia，用一个 reactive 对象足够：
 * 组件里直接读 userStore.token / userStore.nickname 就能响应式更新。
 */
export const userStore = reactive({
  token: localStorage.getItem('user_token') || '',
  username: localStorage.getItem('user_name') || '',
  nickname: localStorage.getItem('user_nickname') || '',

  login(data) {
    this.token = data.token
    this.username = data.username
    this.nickname = data.nickname || data.username
    localStorage.setItem('user_token', this.token)
    localStorage.setItem('user_name', this.username)
    localStorage.setItem('user_nickname', this.nickname)
  },

  logout() {
    this.token = ''
    this.username = ''
    this.nickname = ''
    localStorage.removeItem('user_token')
    localStorage.removeItem('user_name')
    localStorage.removeItem('user_nickname')
  }
})
""")
print("stores/user.js 已生成")

# 2) http 按路径选令牌
p = os.path.join(R, "api", "http.js")
s = open(p, encoding="utf-8").read()
old = """http.interceptors.request.use((config) => {
  const token = localStorage.getItem('admin_token')
  if (token) config.headers.Authorization = 'Bearer ' + token
  return config
})"""
new = """http.interceptors.request.use((config) => {
  // 后台接口用管理员令牌，前台用户接口用普通用户令牌，互不串用
  const url = config.url || ''
  let token = ''
  if (url.startsWith('/admin')) token = localStorage.getItem('admin_token')
  else if (url.startsWith('/user')) token = localStorage.getItem('user_token')
  if (token) config.headers.Authorization = 'Bearer ' + token
  return config
})"""
assert old in s
s = s.replace(old, new, 1)
open(p, "w", encoding="utf-8", newline="").write(s)
print("http.js 已按路径选择令牌")

# 3) api 增加用户接口
p = os.path.join(R, "api", "index.js")
s = open(p, encoding="utf-8").read()
if "userRegister" not in s:
    s += """
/* ---------- 前台用户 ---------- */
export const userRegister = (data) => http.post('/user/register', data)
export const userLogin = (data) => http.post('/user/login', data)
export const userProfile = () => http.get('/user/profile')
export const myFavorites = (params) => http.get('/user/favorites', { params })
export const addFavorite = (relicId) => http.post(`/user/favorites/${relicId}`)
export const removeFavorite = (relicId) => http.delete(`/user/favorites/${relicId}`)
export const isFavorite = (relicId) => http.get(`/user/favorites/${relicId}/exists`)
"""
    open(p, "w", encoding="utf-8", newline="").write(s)
    print("api/index.js 已加用户接口")