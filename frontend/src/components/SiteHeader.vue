<template>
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
        <router-link to="/timeline" class="nav-link">文物时间轴</router-link>
        <router-link to="/map" class="nav-link">出土地图</router-link>
        <router-link to="/recognize" class="nav-link">拍照识别</router-link>
        <router-link to="/admin" class="nav-link admin">后台管理</router-link>

        <div class="user-area">
          <el-dropdown v-if="userStore.token" @command="onCommand">
            <span class="user-btn">
              <el-icon><User /></el-icon> {{ userStore.nickname }}
            </span>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="fav">我的收藏</el-dropdown-item>
                <el-dropdown-item command="logout" divided>退出登录</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
          <a v-else class="login-link" @click="authVisible = true">登录 / 注册</a>
        </div>
      </nav>

      <UserAuthDialog v-model="authVisible" />
    </div>
  </header>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import UserAuthDialog from './UserAuthDialog.vue'
import { userStore } from '@/stores/user'

const router = useRouter()
const authVisible = ref(false)

function onCommand(cmd) {
  if (cmd === 'fav') router.push('/favorites')
  if (cmd === 'logout') {
    userStore.logout()
    ElMessage.success('已退出登录')
  }
}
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

.user-area { display: flex; align-items: center; margin-left: 10px; padding-left: 12px; border-left: 1px solid rgba(255,255,255,.25); }
.user-btn { display: flex; align-items: center; gap: 5px; font-size: 13.5px; color: #fff; cursor: pointer; opacity: .92; }
.user-btn:hover { opacity: 1; }
.login-link { font-size: 13.5px; color: #fff; opacity: .92; cursor: pointer; padding: 6px 10px; border-radius: 6px; }
.login-link:hover { opacity: 1; background: rgba(255,255,255,.12); }

@media (max-width: 768px) {
  .header-inner { height: auto; padding-top: 10px; padding-bottom: 10px; flex-direction: column; align-items: flex-start; }
  .nav { width: 100%; overflow-x: auto; padding-bottom: 2px; }
  .nav-link { padding: 6px 10px; font-size: 13px; }
}
</style>
