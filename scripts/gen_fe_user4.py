p = r"D:\毕业设计\frontend\src\views\FavoritesView.vue"
open(p, "w", encoding="utf-8", newline="").write("""<template>
  <div class="container fav-page">
    <h1 class="section-title">我的收藏</h1>
    <div class="section-sub">共 {{ total }} 件文物</div>

    <div v-if="!userStore.token" class="need-login card">
      <el-icon :size="30"><Star /></el-icon>
      <p>登录后可以收藏感兴趣的文物</p>
      <el-button type="primary" @click="authVisible = true">登录 / 注册</el-button>
    </div>

    <template v-else>
      <div v-loading="loading" class="grid">
        <RelicCard v-for="r in records" :key="r.id" :relic="r" />
      </div>
      <el-empty v-if="!loading && !records.length" description="还没有收藏任何文物，去文物图谱看看吧" />
      <div v-if="total > size" class="pager">
        <el-pagination
          v-model:current-page="page"
          :page-size="size"
          :total="total"
          layout="prev, pager, next, total"
          background
          @current-change="load"
        />
      </div>
    </template>

    <UserAuthDialog v-model="authVisible" @success="load" />
  </div>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import RelicCard from '@/components/RelicCard.vue'
import UserAuthDialog from '@/components/UserAuthDialog.vue'
import { myFavorites } from '@/api'
import { userStore } from '@/stores/user'

const records = ref([])
const total = ref(0)
const page = ref(1)
const size = 12
const loading = ref(false)
const authVisible = ref(false)

async function load() {
  if (!userStore.token) {
    records.value = []
    total.value = 0
    return
  }
  loading.value = true
  try {
    const data = await myFavorites({ page: page.value, size })
    records.value = data.records || []
    total.value = data.total || 0
  } finally {
    loading.value = false
  }
}

onMounted(load)
</script>

<style scoped>
.fav-page { padding-top: 30px; }
.need-login {
  display: flex; flex-direction: column; align-items: center; justify-content: center;
  gap: 10px; padding: 50px 20px; color: var(--ly-muted);
}
.need-login p { margin: 0; font-size: 14px; }
.grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 18px; min-height: 120px; }
.pager { display: flex; justify-content: center; margin-top: 26px; }
@media (max-width: 992px) { .grid { grid-template-columns: repeat(2, 1fr); } }
</style>
""")
print("FavoritesView.vue 已生成")

# 路由
p = r"D:\毕业设计\frontend\src\router\index.js"
s = open(p, encoding="utf-8").read()
if "/favorites" not in s:
    s = s.replace("  { path: '/recognize', name: 'recognize', component: () => import('@/views/RecognizeView.vue') },",
                  "  { path: '/recognize', name: 'recognize', component: () => import('@/views/RecognizeView.vue') },\n"
                  "  { path: '/favorites', name: 'favorites', component: () => import('@/views/FavoritesView.vue') },", 1)
    open(p, "w", encoding="utf-8", newline="").write(s)
    print("路由已加 /favorites")