# -*- coding: utf-8 -*-
import os
R = r'D:\毕业设计\frontend'
def w(rel, s, enc='utf-8'):
    p = os.path.join(R, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w', encoding=enc, newline='') as f:
        f.write(s)
    print('写入', rel)

w('index.html', '''<!doctype html>
<html lang="zh-CN">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>洛阳博物馆 · 文物展示平台</title>
    <meta name="description" content="洛阳博物馆馆藏文物在线展示：文物图谱、出土地图、语音导览与拍照识别" />
  </head>
  <body>
    <div id="app"></div>
    <script type="module" src="/src/main.js"></script>
  </body>
</html>
''')

w('vite.config.js', '''import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import path from 'node:path'

export default defineConfig({
  plugins: [vue()],
  resolve: {
    alias: { '@': path.resolve(__dirname, 'src') }
  },
  server: {
    host: '0.0.0.0',
    port: 5173,
    // 开发时把接口和图片都代理到 Spring Boot，前端代码里统一用相对路径
    proxy: {
      '/api': { target: 'http://127.0.0.1:8080', changeOrigin: true },
      '/uploads': { target: 'http://127.0.0.1:8080', changeOrigin: true }
    }
  }
})
''')

w('src/main.js', '''import { createApp } from 'vue'
import ElementPlus from 'element-plus'
import 'element-plus/dist/index.css'
import zhCn from 'element-plus/es/locale/lang/zh-cn'
import * as ElementPlusIconsVue from '@element-plus/icons-vue'

import App from './App.vue'
import router from './router'
import './styles/main.css'

const app = createApp(App)
for (const [name, comp] of Object.entries(ElementPlusIconsVue)) {
  app.component(name, comp)
}
app.use(ElementPlus, { locale: zhCn })
app.use(router)
app.mount('#app')
''')

w('src/App.vue', '''<template>
  <div class="app-shell">
    <SiteHeader v-if="!isAdmin" />
    <main class="app-main">
      <router-view v-slot="{ Component }">
        <transition name="fade" mode="out-in">
          <component :is="Component" />
        </transition>
      </router-view>
    </main>
    <SiteFooter v-if="!isAdmin" />
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import SiteHeader from '@/components/SiteHeader.vue'
import SiteFooter from '@/components/SiteFooter.vue'

const route = useRoute()
const isAdmin = computed(() => route.path.startsWith('/admin'))
</script>

<style scoped>
.app-shell { min-height: 100vh; display: flex; flex-direction: column; }
.app-main { flex: 1; }
.fade-enter-active, .fade-leave-active { transition: opacity .18s ease; }
.fade-enter-from, .fade-leave-to { opacity: 0; }
</style>
''')

w('src/router/index.js', '''import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  { path: '/', name: 'home', component: () => import('@/views/HomeView.vue') },
  { path: '/relics', name: 'relics', component: () => import('@/views/RelicListView.vue') },
  { path: '/relics/:id', name: 'relic-detail', component: () => import('@/views/RelicDetailView.vue') },
  { path: '/map', name: 'map', component: () => import('@/views/MapView.vue') },
  { path: '/recognize', name: 'recognize', component: () => import('@/views/RecognizeView.vue') },
  { path: '/admin/login', name: 'admin-login', component: () => import('@/views/admin/AdminLogin.vue') },
  {
    path: '/admin',
    component: () => import('@/views/admin/AdminLayout.vue'),
    meta: { admin: true },
    children: [
      { path: '', redirect: '/admin/relics' },
      { path: 'relics', name: 'admin-relics', component: () => import('@/views/admin/AdminRelicList.vue') },
      { path: 'relics/new', name: 'admin-relic-new', component: () => import('@/views/admin/AdminRelicEdit.vue') },
      { path: 'relics/:id/edit', name: 'admin-relic-edit', component: () => import('@/views/admin/AdminRelicEdit.vue') },
      { path: 'categories', name: 'admin-categories', component: () => import('@/views/admin/AdminCategory.vue') }
    ]
  },
  { path: '/:pathMatch(.*)*', redirect: '/' }
]

const router = createRouter({
  history: createWebHistory(),
  routes,
  scrollBehavior: () => ({ top: 0 })
})

router.beforeEach((to) => {
  if (to.meta.admin && !localStorage.getItem('admin_token')) {
    return { name: 'admin-login', query: { redirect: to.fullPath } }
  }
})

export default router
''')

w('src/api/http.js', '''import axios from 'axios'

export const http = axios.create({ baseURL: '/api', timeout: 20000 })

http.interceptors.request.use((config) => {
  const token = localStorage.getItem('admin_token')
  if (token) config.headers.Authorization = 'Bearer ' + token
  return config
})

http.interceptors.response.use(
  (res) => {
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
''')

w('src/api/index.js', '''import { http } from './http'

/* ---------- 公开接口 ---------- */
export const getRelics = (params) => http.get('/relics', { params })
export const getRelic = (id) => http.get(`/relics/${id}`)
export const getRelated = (id) => http.get(`/relics/${id}/related`)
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
''')

w('src/styles/main.css', ''':root {
  --ly-red: #7a1c1c;
  --ly-red-light: #9a2a2a;
  --ly-gold: #b8912f;
  --ly-bg: #f7f3ea;
  --ly-card: #ffffff;
  --ly-text: #2f2f2f;
  --ly-muted: #8a8378;
  --ly-line: #e8e0d2;
  --ly-radius: 10px;
  --ly-shadow: 0 2px 10px rgba(60, 40, 20, .07);
}

* { box-sizing: border-box; }

html, body {
  margin: 0;
  padding: 0;
  background: var(--ly-bg);
  color: var(--ly-text);
  font-family: "PingFang SC", "Microsoft YaHei", "Helvetica Neue", Arial, sans-serif;
  -webkit-font-smoothing: antialiased;
}

a { color: inherit; text-decoration: none; }

.container {
  width: 100%;
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 20px;
}

.section-title {
  font-family: "Songti SC", "SimSun", serif;
  font-size: 24px;
  color: var(--ly-red);
  letter-spacing: 2px;
  margin: 0 0 6px;
}

.section-sub {
  font-size: 13px;
  color: var(--ly-muted);
  margin-bottom: 20px;
}

.card {
  background: var(--ly-card);
  border-radius: var(--ly-radius);
  box-shadow: var(--ly-shadow);
}

.muted { color: var(--ly-muted); }

.el-button--primary {
  --el-button-bg-color: var(--ly-red);
  --el-button-border-color: var(--ly-red);
  --el-button-hover-bg-color: var(--ly-red-light);
  --el-button-hover-border-color: var(--ly-red-light);
}

@media (max-width: 768px) {
  .container { padding: 0 14px; }
  .section-title { font-size: 20px; }
}
''')

w('src/components/SiteHeader.vue', '''<template>
  <header class="site-header">
    <div class="container header-inner">
      <router-link to="/" class="brand">
        <span class="brand-mark">洛</span>
        <span class="brand-text">
          <strong>洛阳博物馆</strong>
          <small>文物展示平台</small>
        </span>
      </router-link>
      <nav class="nav">
        <router-link to="/" class="nav-link">首页</router-link>
        <router-link to="/relics" class="nav-link">文物图谱</router-link>
        <router-link to="/map" class="nav-link">出土地图</router-link>
        <router-link to="/recognize" class="nav-link">拍照识别</router-link>
        <router-link to="/admin" class="nav-link admin">后台管理</router-link>
      </nav>
    </div>
  </header>
</template>

<script setup>
</script>

<style scoped>
.site-header {
  background: var(--ly-red);
  color: #fff;
  position: sticky;
  top: 0;
  z-index: 100;
  box-shadow: 0 2px 12px rgba(0, 0, 0, .18);
}
.header-inner {
  display: flex;
  align-items: center;
  justify-content: space-between;
  height: 68px;
  gap: 16px;
}
.brand { display: flex; align-items: center; gap: 10px; }
.brand-mark {
  width: 38px; height: 38px; border-radius: 50%;
  background: #fff; color: var(--ly-red);
  display: flex; align-items: center; justify-content: center;
  font-family: "Songti SC", serif; font-size: 20px; font-weight: 700;
}
.brand-text { display: flex; flex-direction: column; line-height: 1.25; }
.brand-text strong { font-size: 17px; letter-spacing: 3px; }
.brand-text small { font-size: 11px; opacity: .78; letter-spacing: 2px; }
.nav { display: flex; align-items: center; gap: 4px; }
.nav-link {
  padding: 8px 14px;
  font-size: 14px;
  border-radius: 6px;
  opacity: .88;
  transition: .18s;
  white-space: nowrap;
}
.nav-link:hover { opacity: 1; background: rgba(255, 255, 255, .12); }
.nav-link.router-link-exact-active { opacity: 1; background: rgba(255, 255, 255, .18); font-weight: 600; }
.nav-link.admin { opacity: .7; font-size: 13px; margin-left: 8px; border-left: 1px solid rgba(255,255,255,.25); border-radius: 0 6px 6px 0; }

@media (max-width: 768px) {
  .header-inner { height: auto; padding-top: 10px; padding-bottom: 10px; flex-direction: column; align-items: flex-start; }
  .nav { width: 100%; overflow-x: auto; padding-bottom: 2px; }
  .nav-link { padding: 6px 10px; font-size: 13px; }
}
</style>
''')

w('src/components/SiteFooter.vue', '''<template>
  <footer class="site-footer">
    <div class="container footer-inner">
      <div>
        <strong>洛阳博物馆 · 文物展示平台</strong>
        <p>数据来源：洛阳博物馆官网「典藏精选」栏目　　本项目为毕业设计作品，非官方站点</p>
      </div>
      <div class="links">
        <router-link to="/relics">文物图谱</router-link>
        <router-link to="/map">出土地图</router-link>
        <router-link to="/recognize">拍照识别</router-link>
      </div>
    </div>
  </footer>
</template>

<style scoped>
.site-footer {
  background: #2b201c;
  color: #d8cfc2;
  padding: 26px 0;
  font-size: 13px;
  margin-top: 40px;
}
.footer-inner { display: flex; justify-content: space-between; gap: 20px; flex-wrap: wrap; }
.footer-inner strong { color: #fff; letter-spacing: 1px; }
.footer-inner p { margin: 6px 0 0; font-size: 12px; color: #a89c8c; }
.links { display: flex; gap: 18px; align-items: center; }
.links a:hover { color: #fff; }
</style>
''')

w('src/components/RelicCard.vue', '''<template>
  <router-link :to="`/relics/${relic.id}`" class="relic-card">
    <div class="thumb">
      <img :src="relic.coverUrl || '/uploads/placeholder.svg'" :alt="relic.name" loading="lazy" />
      <span v-if="relic.levelName" class="level">{{ relic.levelName }}</span>
    </div>
    <div class="body">
      <h3>{{ relic.name }}</h3>
      <div class="tags">
        <span v-if="relic.dynastyName">{{ relic.dynastyName }}</span>
        <span v-if="relic.categoryName">{{ relic.categoryName }}</span>
      </div>
      <p v-if="relic.summary">{{ relic.summary }}</p>
    </div>
  </router-link>
</template>

<script setup>
defineProps({ relic: { type: Object, required: true } })
</script>

<style scoped>
.relic-card {
  display: block;
  background: #fff;
  border-radius: var(--ly-radius);
  overflow: hidden;
  box-shadow: var(--ly-shadow);
  transition: transform .22s ease, box-shadow .22s ease;
}
.relic-card:hover { transform: translateY(-4px); box-shadow: 0 10px 26px rgba(80, 40, 20, .14); }
.thumb { position: relative; aspect-ratio: 4 / 3; background: #f1ece1; overflow: hidden; }
.thumb img { width: 100%; height: 100%; object-fit: contain; transition: transform .35s ease; }
.relic-card:hover .thumb img { transform: scale(1.05); }
.level {
  position: absolute; left: 10px; top: 10px;
  background: rgba(122, 28, 28, .9); color: #fff;
  font-size: 11px; padding: 2px 8px; border-radius: 10px;
}
.body { padding: 12px 14px 16px; }
h3 {
  margin: 0 0 8px;
  font-family: "Songti SC", "SimSun", serif;
  font-size: 17px; color: #2f2f2f; letter-spacing: 1px;
  white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
}
.tags { display: flex; gap: 6px; margin-bottom: 8px; }
.tags span {
  font-size: 11px; color: #8a6a3a; background: #f6efe2;
  padding: 2px 8px; border-radius: 10px;
}
p {
  margin: 0; font-size: 12.5px; line-height: 1.6; color: #7b7469;
  display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden;
}
</style>
''')