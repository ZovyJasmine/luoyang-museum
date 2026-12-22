# -*- coding: utf-8 -*-
import os
R = r'D:\毕业设计\frontend'
def w(rel, s):
    p = os.path.join(R, rel); os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, 'w', encoding='utf-8', newline='').write(s); print('写入', rel)

w('src/views/RelicListView.vue', '''<template>
  <div class="container list-page">
    <div class="page-head">
      <h1 class="section-title">文物图谱</h1>
      <div class="section-sub">共 {{ total }} 件馆藏文物</div>
    </div>

    <div class="filters card">
      <el-input
        v-model="query.keyword"
        placeholder="搜索文物名称或简介"
        clearable
        class="search"
        @keyup.enter="reload"
        @clear="reload"
      >
        <template #prefix><el-icon><Search /></el-icon></template>
      </el-input>

      <el-select v-model="query.dynastyId" placeholder="全部朝代" clearable class="sel" @change="reload">
        <el-option v-for="d in dynasties" :key="d.id" :label="d.name" :value="d.id" />
      </el-select>

      <el-select v-model="query.categoryId" placeholder="全部类别" clearable class="sel" @change="reload">
        <el-option v-for="c in categories" :key="c.id" :label="c.name" :value="c.id" />
      </el-select>

      <el-radio-group v-model="query.sort" size="default" @change="reload">
        <el-radio-button value="default">默认</el-radio-button>
        <el-radio-button value="hot">最热</el-radio-button>
        <el-radio-button value="latest">最新</el-radio-button>
      </el-radio-group>

      <el-button @click="reset">重置</el-button>
    </div>

    <div v-loading="loading" class="grid">
      <RelicCard v-for="r in records" :key="r.id" :relic="r" />
    </div>

    <el-empty v-if="!loading && !records.length" description="没有找到符合条件的文物" />

    <div v-if="total > query.size" class="pager">
      <el-pagination
        v-model:current-page="query.page"
        :page-size="query.size"
        :total="total"
        layout="prev, pager, next, jumper, total"
        background
        @current-change="load"
      />
    </div>
  </div>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { useRoute } from 'vue-router'
import RelicCard from '@/components/RelicCard.vue'
import { getCategories, getRelics } from '@/api'

const route = useRoute()
const records = ref([])
const total = ref(0)
const loading = ref(true)
const dynasties = ref([])
const categories = ref([])

const query = reactive({
  page: 1,
  size: 12,
  keyword: '',
  dynastyId: null,
  categoryId: null,
  sort: 'default'
})

async function load() {
  loading.value = true
  try {
    const data = await getRelics({
      page: query.page,
      size: query.size,
      keyword: query.keyword || undefined,
      dynastyId: query.dynastyId || undefined,
      categoryId: query.categoryId || undefined,
      sort: query.sort
    })
    records.value = data.records || []
    total.value = data.total || 0
  } finally {
    loading.value = false
  }
}

function reload() {
  query.page = 1
  load()
}

function reset() {
  query.keyword = ''
  query.dynastyId = null
  query.categoryId = null
  query.sort = 'default'
  reload()
}

onMounted(async () => {
  if (route.query.keyword) query.keyword = String(route.query.keyword)
  if (route.query.categoryId) query.categoryId = Number(route.query.categoryId)
  if (route.query.dynastyId) query.dynastyId = Number(route.query.dynastyId)
  const [d, c] = await Promise.all([getCategories('dynasty'), getCategories('category')])
  dynasties.value = d || []
  categories.value = c || []
  load()
})
</script>

<style scoped>
.list-page { padding-top: 30px; }
.page-head { margin-bottom: 16px; }
.filters {
  display: flex; gap: 12px; align-items: center; flex-wrap: wrap;
  padding: 14px 16px; margin-bottom: 22px;
}
.search { width: 260px; }
.sel { width: 150px; }
.grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 18px; min-height: 160px; }
.pager { display: flex; justify-content: center; margin-top: 30px; }
@media (max-width: 992px) {
  .grid { grid-template-columns: repeat(2, 1fr); }
  .search { width: 100%; }
  .sel { width: calc(50% - 6px); }
}
</style>
''')

w('src/views/RelicDetailView.vue', '''<template>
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
          </div>
        </div>
      </div>

      <div class="section card">
        <h2 class="section-title">文物详细介绍</h2>
        <p class="desc">{{ relic.description }}</p>
      </div>

      <div v-if="related.length" class="section">
        <h2 class="section-title">相关文物</h2>
        <div class="grid">
          <RelicCard v-for="r in related" :key="r.id" :relic="r" />
        </div>
      </div>
    </template>

    <el-empty v-else-if="!loading" description="文物不存在或已下架" />
  </div>
</template>

<script setup>
import { onMounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import RelicCard from '@/components/RelicCard.vue'
import { getRelic, getRelated } from '@/api'

const route = useRoute()
const router = useRouter()
const relic = ref(null)
const related = ref([])
const loading = ref(true)
const audioDuration = ref('—')

function onMeta(e) {
  const d = Math.round(e.target.duration || 0)
  if (d) audioDuration.value = d
}

async function load() {
  loading.value = true
  try {
    const id = route.params.id
    relic.value = await getRelic(id)
    related.value = (await getRelated(id).catch(() => [])) || []
  } catch (e) {
    relic.value = null
    ElMessage.error(e.message || '加载失败')
  } finally {
    loading.value = false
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
''')