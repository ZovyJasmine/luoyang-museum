<template>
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
    localStorage.setItem('admin_role', data.role || 'SUPER')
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
