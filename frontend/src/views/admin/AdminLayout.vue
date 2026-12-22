<template>
  <div class="admin-shell">
    <aside class="side">
      <div class="logo">
        <span class="mark">洛</span>
        <div><b>洛阳博物馆</b><small>后台管理</small></div>
      </div>
      <nav>
        <router-link to="/admin/dashboard" class="item"><el-icon><DataLine /></el-icon> 数据看板</router-link>
        <router-link to="/admin/relics" class="item"><el-icon><Collection /></el-icon> 文物管理</router-link>
        <router-link to="/admin/categories" class="item"><el-icon><Files /></el-icon> 分类管理</router-link>
        <!-- 用户管理仅超级管理员可见，内容管理员看不到这个入口 -->
        <router-link v-if="isAdmin" to="/admin/users" class="item">
          <el-icon><UserFilled /></el-icon> 用户管理
        </router-link>
        <router-link v-if="isAdmin" to="/admin/accounts" class="item">
          <el-icon><Avatar /></el-icon> 管理员账号
        </router-link>
        <router-link v-if="isAdmin" to="/admin/logs" class="item">
          <el-icon><Tickets /></el-icon> 操作日志
        </router-link>
      </nav>
      <router-link to="/" class="back">← 返回前台</router-link>
    </aside>
    <div class="main">
      <header class="topbar">
        <span class="crumb">{{ title }}</span>
        <div class="right">
          <router-link to="/" class="to-front">
            <el-icon><Back /></el-icon> 返回前台
          </router-link>
          <span class="user">
            <el-icon><User /></el-icon> {{ name }}
            <el-tag size="small" :type="roleTagType" effect="plain">{{ roleText }}</el-tag>
          </span>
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
const role = localStorage.getItem('admin_role') || 'SUPER'

const isAdmin = computed(() => role === 'ADMIN' || role === 'SUPER')
const roleText = computed(() => ({ SUPER: '超级管理员', ADMIN: '超级管理员', EDITOR: '内容管理员' }[role] || '管理员'))
const roleTagType = computed(() => (isAdmin.value ? 'danger' : 'warning'))

const title = computed(() => {
  if (route.path.includes('dashboard')) return '数据看板'
  if (route.path.includes('users')) return '用户管理'
  if (route.path.includes('accounts')) return '管理员账号'
  if (route.path.includes('logs')) return '操作日志'
  if (route.path.includes('categories')) return '分类管理'
  if (route.path.includes('new')) return '新增文物'
  if (route.path.includes('edit')) return '编辑文物'
  return '文物管理'
})

function logout() {
  localStorage.removeItem('admin_token')
  localStorage.removeItem('admin_name')
  localStorage.removeItem('admin_role')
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
.to-front {
  display: inline-flex; align-items: center; gap: 4px;
  font-size: 13px; color: #8a8378; padding: 5px 10px;
  border-radius: 6px; transition: .18s;
}
.to-front:hover { color: var(--ly-red); background: #f7f1e6; }

.user { font-size: 13px; color: var(--ly-muted); display: flex; align-items: center; gap: 6px; }
.content { padding: 22px; flex: 1; }
</style>
