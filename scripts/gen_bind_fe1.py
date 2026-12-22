R = r"D:\毕业设计\frontend\src"
NL = chr(10)

# 1) userStore 存 id
p = R + r"\stores\user.js"
s = open(p, encoding="utf-8").read()
if "this.id" not in s:
    s = s.replace("  token: localStorage.getItem('user_token') || '',",
                  "  id: localStorage.getItem('user_id') || ''," + NL +
                  "  token: localStorage.getItem('user_token') || '',", 1)
    s = s.replace("  login(data) {" + NL + "    this.token = data.token",
                  "  login(data) {" + NL +
                  "    this.id = data.id ? String(data.id) : ''" + NL +
                  "    localStorage.setItem('user_id', this.id)" + NL +
                  "    this.token = data.token", 1)
    s = s.replace("  logout() {" + NL + "    this.token = ''",
                  "  logout() {" + NL +
                  "    this.id = ''" + NL +
                  "    localStorage.removeItem('user_id')" + NL +
                  "    this.token = ''", 1)
    open(p, "w", encoding="utf-8", newline="").write(s)
    print("userStore 已存 id")

# 2) api
p = R + r"\api\index.js"
s = open(p, encoding="utf-8").read()
if "userBehavior" not in s:
    s += chr(10) + """export const userBehavior = (data) => http.post('/user/behavior', data)
export const getUserRecommend = (limit = 6) => http.get('/user/recommend', { params: { limit } })
"""
    open(p, "w", encoding="utf-8", newline="").write(s)
    print("api 已加行为与推荐")

# 3) sessionKey 用账号
p = R + r"\components\AgentChat.vue"
s = open(p, encoding="utf-8").read()
old = """function sessionKey() {
  let k = localStorage.getItem('agent_session')"""
new = """function sessionKey() {
  // 登录用户固定用 u{id}，换浏览器、清缓存都能接上同一份历史
  if (userStore.token && userStore.id) return "u" + userStore.id
  let k = localStorage.getItem('agent_session')"""
assert old in s
s = s.replace(old, new, 1)
open(p, "w", encoding="utf-8", newline="").write(s)
print("AgentChat 会话已绑定账号")