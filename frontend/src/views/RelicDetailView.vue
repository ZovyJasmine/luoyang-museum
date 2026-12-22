<template>
  <div v-loading="loading" class="container detail-page">
    <template v-if="relic">
      <el-breadcrumb separator="/" class="crumb">
        <el-breadcrumb-item :to="{ path: '/' }">首页</el-breadcrumb-item>
        <el-breadcrumb-item :to="{ path: '/relics' }">文物图谱</el-breadcrumb-item>
        <el-breadcrumb-item>{{ relic.name }}</el-breadcrumb-item>
      </el-breadcrumb>

      <div class="main card">
        <div class="visual">
          <img :src="relic.coverUrl || '/uploads/placeholder.svg'" :alt="relic.name" />
          <div v-if="relic.colors?.length" class="colors">
            <span class="colors-label">器物主色</span>
            <span
              v-for="(c, i) in relic.colors"
              :key="i"
              class="swatch"
              :style="{ background: c.colorHex }"
              :title="c.colorName"
            ></span>
          </div>
        </div>

        <div class="info">
          <h1>{{ relic.name }}</h1>
          <div class="badges">
            <span v-if="relic.dynastyName">{{ relic.dynastyName }}</span>
            <span v-if="relic.categoryName">{{ relic.categoryName }}</span>
            <span v-if="relic.levelName" class="gold">{{ relic.levelName }}文物</span>
          </div>

          <p class="summary">{{ relic.summary }}</p>

          <!-- 语音导览 -->
          <div v-if="relic.audioUrl" class="audio-box">
            <div class="audio-title">
              <el-icon><Headset /></el-icon>
              <span>语音讲解</span>
              <small>约 {{ audioDuration }} 秒</small>
            </div>
            <audio ref="audioEl" :src="relic.audioUrl" controls preload="metadata" @loadedmetadata="onMeta" />
          </div>

          <el-descriptions :column="2" border class="meta">
            <el-descriptions-item label="文物编号">{{ relic.relicNo || '—' }}</el-descriptions-item>
            <el-descriptions-item label="出土年份">{{ relic.unearthedYear || '—' }}</el-descriptions-item>
            <el-descriptions-item label="尺寸">{{ relic.sizeText || '—' }}</el-descriptions-item>
            <el-descriptions-item label="重量">{{ relic.weightText || '—' }}</el-descriptions-item>
            <el-descriptions-item label="出土地" :span="2">
              <span>{{ relic.provenance || '—' }}</span>
              <el-button
                v-if="relic.siteId"
                link
                type="primary"
                class="map-link"
                @click="goMap"
              >
                在地图上查看 →
              </el-button>
            </el-descriptions-item>
          </el-descriptions>

          <div class="actions">
            <el-button v-if="relic.siteId" type="primary" @click="goMap">
              <el-icon><Location /></el-icon> 看出土地图
            </el-button>
            <el-button @click="goRecognize">
              <el-icon><Camera /></el-icon> 拍照识别
            </el-button>
            <el-button :type="fav ? 'warning' : 'default'" :loading="favBusy" @click="toggleFav">
              <el-icon><Star /></el-icon> {{ fav ? '已收藏' : '收藏' }}
            </el-button>
          </div>
        </div>
      </div>

      <div class="section card">
        <h2 class="section-title">文物详细介绍</h2>
        <p class="desc">{{ relic.description }}</p>
      </div>

      <div v-if="related.length" class="section">
        <h2 class="section-title">相似文物</h2>
        <div class="grid">
          <RelicCard v-for="r in related" :key="r.id" :relic="r" />
        </div>
      </div>
    </template>

    <el-empty v-else-if="!loading" description="文物不存在或已下架" />

    <UserAuthDialog v-model="authVisible" @success="loadFav" />
  </div>
</template>

<script setup>
import { onMounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import RelicCard from '@/components/RelicCard.vue'
import UserAuthDialog from '@/components/UserAuthDialog.vue'
import { addFavorite, getRelic, getSimilar, isFavorite, removeFavorite, userBehavior } from '@/api'
import { userStore } from '@/stores/user'

const route = useRoute()
const router = useRouter()
const relic = ref(null)
const related = ref([])
const loading = ref(true)
const audioDuration = ref('—')
const fav = ref(false)
const favBusy = ref(false)
const authVisible = ref(false)

function onMeta(e) {
  const d = Math.round(e.target.duration || 0)
  if (d) audioDuration.value = d
}

async function load() {
  loading.value = true
  try {
    const id = route.params.id
    relic.value = await getRelic(id)
    related.value = (await getSimilar(id).catch(() => [])) || []
    loadFav()
    // 登录用户记录浏览行为，用于偏好分析
    if (userStore.token) {
      userBehavior({ type: 'view', relicId: Number(id) }).catch(() => {})
    }
  } catch (e) {
    relic.value = null
    ElMessage.error(e.message || '加载失败')
  } finally {
    loading.value = false
  }
}

async function loadFav() {
  if (!userStore.token || !relic.value) {
    fav.value = false
    return
  }
  try {
    fav.value = await isFavorite(relic.value.id)
  } catch {
    fav.value = false
  }
}

async function toggleFav() {
  if (!relic.value) return
  if (!userStore.token) {
    authVisible.value = true
    return
  }
  favBusy.value = true
  try {
    if (fav.value) {
      await removeFavorite(relic.value.id)
      fav.value = false
      ElMessage.success('已取消收藏')
    } else {
      await addFavorite(relic.value.id)
      fav.value = true
      ElMessage.success('收藏成功')
    }
  } catch (e) {
    ElMessage.error(e.message || '操作失败')
  } finally {
    favBusy.value = false
  }
}

function goMap() {
  router.push({ path: '/map', query: { siteId: relic.value.siteId, name: relic.value.name } })
}

function goRecognize() {
  router.push('/recognize')
}

onMounted(load)
watch(() => route.params.id, load)
</script>

<style scoped>
.detail-page { padding-top: 22px; }
.crumb { margin-bottom: 14px; }
.main { display: grid; grid-template-columns: 1fr 1fr; gap: 0; overflow: hidden; }
.visual { background: #f4efe4; display: flex; flex-direction: column; align-items: center; justify-content: center; padding: 24px; min-height: 420px; }
.visual img { width: 100%; max-height: 420px; object-fit: contain; }
.colors { display: flex; align-items: center; gap: 8px; margin-top: 16px; }
.colors-label { font-size: 12px; color: var(--ly-muted); }
.swatch { width: 18px; height: 18px; border-radius: 50%; border: 2px solid #fff; box-shadow: 0 0 0 1px #ddd; }
.info { padding: 30px 32px; }
.info h1 { font-family: "Songti SC", serif; font-size: 28px; margin: 0 0 12px; letter-spacing: 2px; color: #3a2a22; }
.badges { display: flex; gap: 8px; flex-wrap: wrap; margin-bottom: 14px; }
.badges span { font-size: 12px; color: #8a6a3a; background: #f6efe2; padding: 3px 10px; border-radius: 12px; }
.badges span.gold { background: #fdf3dc; color: #a3730f; }
.summary { font-size: 14px; line-height: 1.85; color: #5f574c; margin: 0 0 18px; }
.audio-box { background: #faf6ee; border: 1px solid #efe6d6; border-radius: 9px; padding: 12px 14px; margin-bottom: 18px; }
.audio-title { display: flex; align-items: center; gap: 6px; font-size: 13px; color: var(--ly-red); margin-bottom: 8px; }
.audio-title small { color: var(--ly-muted); margin-left: auto; }
.audio-box audio { width: 100%; height: 34px; }
.meta { margin-bottom: 18px; }
.map-link { margin-left: 6px; }
.actions { display: flex; gap: 10px; flex-wrap: wrap; }
.section { margin-top: 26px; }
.section.card { padding: 24px 28px; }
.desc { font-size: 14px; line-height: 2; color: #5f574c; margin: 8px 0 0; white-space: pre-wrap; }
.grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 18px; margin-top: 16px; }

@media (max-width: 992px) {
  .main { grid-template-columns: 1fr; }
  .info { padding: 22px; }
  .grid { grid-template-columns: repeat(2, 1fr); }
}
</style>
