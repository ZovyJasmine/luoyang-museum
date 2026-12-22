# -*- coding: utf-8 -*-
import os
R = r'D:\毕业设计\frontend'
def w(rel, s):
    p = os.path.join(R, rel); os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, 'w', encoding='utf-8', newline='').write(s); print('写入', rel)

w('src/views/admin/AdminLogin.vue', '''<template>
  <div class="login-page">
    <div class="login-card">
      <div class="brand">
        <span class="mark">洛</span>
        <div>
          <h1>洛阳博物馆</h1>
          <p>文物展示平台 · 后台管理</p>
        </div>
      </div>
      <el-form :model="form" @submit.prevent="submit">
        <el-form-item>
          <el-input v-model="form.username" placeholder="用户名" size="large">
            <template #prefix><el-icon><User /></el-icon></template>
          </el-input>
        </el-form-item>
        <el-form-item>
          <el-input v-model="form.password" type="password" placeholder="密码" size="large" show-password @keyup.enter="submit">
            <template #prefix><el-icon><Lock /></el-icon></template>
          </el-input>
        </el-form-item>
        <el-button type="primary" size="large" class="btn" :loading="busy" @click="submit">登 录</el-button>
      </el-form>
      <router-link to="/" class="back">← 返回前台</router-link>
    </div>
  </div>
</template>

<script setup>
import { reactive, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { adminLogin } from '@/api'

const router = useRouter()
const route = useRoute()
const busy = ref(false)
const form = reactive({ username: 'admin', password: '' })

async function submit() {
  if (!form.username || !form.password) return ElMessage.warning('请输入用户名和密码')
  busy.value = true
  try {
    const data = await adminLogin({ username: form.username, password: form.password })
    localStorage.setItem('admin_token', data.token)
    localStorage.setItem('admin_name', data.nickname || data.username || form.username)
    ElMessage.success('登录成功')
    router.replace(route.query.redirect || '/admin')
  } catch (e) {
    ElMessage.error(e.message || '登录失败')
  } finally {
    busy.value = false
  }
}
</script>

<style scoped>
.login-page {
  min-height: 100vh; display: flex; align-items: center; justify-content: center;
  background: radial-gradient(900px 480px at 50% 0%, #fdf8ee, #efe7d8);
}
.login-card { width: 380px; background: #fff; border-radius: 14px; padding: 32px 30px 26px; box-shadow: 0 18px 50px rgba(70, 40, 20, .14); }
.brand { display: flex; align-items: center; gap: 12px; margin-bottom: 26px; }
.mark { width: 44px; height: 44px; border-radius: 50%; background: var(--ly-red); color: #fff; display: flex; align-items: center; justify-content: center; font-family: "Songti SC", serif; font-size: 22px; }
.brand h1 { margin: 0; font-size: 18px; letter-spacing: 3px; color: #3a2a22; }
.brand p { margin: 3px 0 0; font-size: 12px; color: var(--ly-muted); letter-spacing: 1px; }
.btn { width: 100%; letter-spacing: 6px; }
.back { display: block; text-align: center; margin-top: 16px; font-size: 12px; color: var(--ly-muted); }
.back:hover { color: var(--ly-red); }
</style>
''')

w('src/views/admin/AdminLayout.vue', '''<template>
  <div class="admin-shell">
    <aside class="side">
      <div class="logo">
        <span class="mark">洛</span>
        <div><b>洛阳博物馆</b><small>后台管理</small></div>
      </div>
      <nav>
        <router-link to="/admin/relics" class="item"><el-icon><Collection /></el-icon> 文物管理</router-link>
        <router-link to="/admin/categories" class="item"><el-icon><Files /></el-icon> 分类管理</router-link>
      </nav>
      <router-link to="/" class="back">← 返回前台</router-link>
    </aside>
    <div class="main">
      <header class="topbar">
        <span class="crumb">{{ title }}</span>
        <div class="right">
          <span class="user"><el-icon><User /></el-icon> {{ name }}</span>
          <el-button link type="danger" @click="logout">退出登录</el-button>
        </div>
      </header>
      <main class="content">
        <router-view />
      </main>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'

const route = useRoute()
const router = useRouter()
const name = localStorage.getItem('admin_name') || 'admin'
const title = computed(() => {
  if (route.path.includes('categories')) return '分类管理'
  if (route.path.includes('new')) return '新增文物'
  if (route.path.includes('edit')) return '编辑文物'
  return '文物管理'
})

function logout() {
  localStorage.removeItem('admin_token')
  localStorage.removeItem('admin_name')
  router.replace('/admin/login')
}
</script>

<style scoped>
.admin-shell { display: flex; min-height: 100vh; background: #f5f2ec; }
.side { width: 210px; flex: none; background: #2b201c; color: #d8cfc2; display: flex; flex-direction: column; padding: 20px 14px; }
.logo { display: flex; align-items: center; gap: 10px; padding: 0 6px 20px; border-bottom: 1px solid rgba(255,255,255,.1); margin-bottom: 12px; }
.mark { width: 34px; height: 34px; border-radius: 50%; background: var(--ly-red); color: #fff; display: flex; align-items: center; justify-content: center; font-family: "Songti SC", serif; }
.logo b { display: block; font-size: 14px; color: #fff; letter-spacing: 1px; }
.logo small { font-size: 11px; color: #a89c8c; }
nav { flex: 1; display: flex; flex-direction: column; gap: 4px; }
.item { display: flex; align-items: center; gap: 8px; padding: 10px 12px; border-radius: 7px; font-size: 13.5px; color: #cfc4b5; }
.item:hover { background: rgba(255,255,255,.08); color: #fff; }
.item.router-link-active { background: var(--ly-red); color: #fff; }
.back { font-size: 12px; color: #a89c8c; padding: 8px 12px; }
.back:hover { color: #fff; }
.main { flex: 1; display: flex; flex-direction: column; min-width: 0; }
.topbar { height: 56px; background: #fff; border-bottom: 1px solid var(--ly-line); display: flex; align-items: center; justify-content: space-between; padding: 0 22px; }
.crumb { font-size: 14px; color: #3a3a3a; letter-spacing: 1px; }
.right { display: flex; align-items: center; gap: 14px; }
.user { font-size: 13px; color: var(--ly-muted); display: flex; align-items: center; gap: 4px; }
.content { padding: 22px; flex: 1; }
</style>
''')