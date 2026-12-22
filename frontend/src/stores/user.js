import { reactive } from 'vue'

/**
 * 前台登录状态。没有引入 Pinia，用一个 reactive 对象足够：
 * 组件里直接读 userStore.token / userStore.nickname 就能响应式更新。
 */
export const userStore = reactive({
  id: localStorage.getItem('user_id') || '',
  token: localStorage.getItem('user_token') || '',
  username: localStorage.getItem('user_name') || '',
  nickname: localStorage.getItem('user_nickname') || '',

  login(data) {
    this.id = data.id ? String(data.id) : ''
    localStorage.setItem('user_id', this.id)
    this.token = data.token
    this.username = data.username
    this.nickname = data.nickname || data.username
    localStorage.setItem('user_token', this.token)
    localStorage.setItem('user_name', this.username)
    localStorage.setItem('user_nickname', this.nickname)
  },

  logout() {
    this.id = ''
    localStorage.removeItem('user_id')
    this.token = ''
    this.username = ''
    this.nickname = ''
    localStorage.removeItem('user_token')
    localStorage.removeItem('user_name')
    localStorage.removeItem('user_nickname')
  }
})
