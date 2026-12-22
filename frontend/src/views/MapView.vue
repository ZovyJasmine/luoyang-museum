<template>
  <div class="map-page">
    <aside class="side">
      <div class="side-head">
        <h2>文物出土地</h2>
        <p>{{ sites.length }} 处出土地 · {{ totalRelics }} 件文物</p>
      </div>
      <div class="side-search">
        <el-input v-model="keyword" placeholder="搜索文物或地点" clearable>
          <template #prefix><el-icon><Search /></el-icon></template>
        </el-input>
      </div>
      <div class="side-list">
        <div
          v-for="s in filtered"
          :key="s.id"
          class="site-row"
          :class="{ active: activeId === s.id }"
          @click="focusSite(s)"
        >
          <div class="site-main">
            <span class="site-name">{{ s.name }}</span>
            <span class="site-count">{{ s.relicCount }}</span>
          </div>
          <div class="site-tags">
            <span>{{ precisionText(s.precision) }}</span>
            <span class="names">{{ s.items.map(i => i.name).slice(0, 2).join('、') }}{{ s.items.length > 2 ? ' 等' : '' }}</span>
          </div>
        </div>
        <el-empty v-if="!filtered.length" description="没有匹配的出土地" :image-size="70" />
      </div>
    </aside>

    <div class="map-wrap">
      <div id="amap" class="map"></div>
      <div v-if="loading" class="map-mask" v-loading="true" element-loading-text="正在加载地图…"></div>
    </div>
  </div>
</template>

<script setup>
import { computed, nextTick, onBeforeUnmount, onMounted, ref } from 'vue'
import { useRoute } from 'vue-router'
import AMapLoader from '@amap/amap-jsapi-loader'
import { getSites } from '@/api'

const AMAP_KEY = import.meta.env.VITE_AMAP_KEY
const AMAP_SECRET = import.meta.env.VITE_AMAP_SECURITY_CODE

const route = useRoute()
const sites = ref([])
const keyword = ref('')
const activeId = ref(null)
const loading = ref(true)

let map = null
let info = null
let lastMarkerClick = 0
const markers = new Map()

const totalRelics = computed(() => sites.value.reduce((a, s) => a + (s.relicCount || 0), 0))
const filtered = computed(() => {
  const k = keyword.value.trim()
  if (!k) return sites.value
  return sites.value.filter(s => s.name.includes(k) || s.items.some(i => i.name.includes(k)))
})

function precisionText(p) {
  return { exact: '位置精确', village: '村庄/街道', approx: '大致位置', unknown: '位置不详' }[p] || '大致位置'
}

function focusSite(s, zoom = 13) {
  activeId.value = s.id
  if (!map) return
  map.setZoomAndCenter(zoom, [Number(s.lng), Number(s.lat)], false, 420)
  setTimeout(() => openInfo(s), 430)
}

function openInfo(s) {
  if (!info) return
  const items = (s.items || []).map(i => `
    <div class="iw-item">
      <a href="/relics/${i.id}" target="_blank" rel="noopener">
        ${i.coverUrl ? `<img class="iw-cover" src="${i.coverUrl}" alt="">` : ''}
        <div class="iw-txt">
          <b>${i.name}</b><span>${i.dynastyName || ''} · ${i.categoryName || ''}</span>
          <p>${i.summary || ''}</p>
        </div>
      </a>
    </div>`).join('')
  info.setContent(`
    <div class="iw">
      <h3>${s.name}</h3>
      <div class="iw-meta">出土 ${s.items.length} 件 · ${precisionText(s.precision)}</div>
      ${items}
    </div>`)
  info.open(map, new AMap.LngLat(Number(s.lng), Number(s.lat)))

  // 弹窗内容挂在 body 下，滚轮会冒泡给地图导致缩放。
  // 鼠标进入时关掉地图滚轮缩放，离开再打开，这样列表可以正常滚动。
  requestAnimationFrame(() => {
    const el = document.querySelector('.iw') || document.querySelector('.amap-info-content')
    if (!el) return
    el.style.overscrollBehavior = 'contain'
    el.onmouseenter = () => map.setStatus({ scrollWheel: false })
    el.onmouseleave = () => map.setStatus({ scrollWheel: true })
    el.onwheel = (e) => e.stopPropagation()
  })
}

onMounted(async () => {
  window._AMapSecurityConfig = { securityJsCode: AMAP_SECRET }
  const [AMap, data] = await Promise.all([
    AMapLoader.load({ key: AMAP_KEY, version: '2.0', plugins: [] }),
    getSites()
  ])
  window.AMap = AMap
  sites.value = data || []
  loading.value = false

  await nextTick()
  map = new AMap.Map('amap', {
    zoom: 10.5,
    center: [112.45, 34.66],
    mapStyle: 'amap://styles/whitesmoke',
    resizeEnable: true
  })
  info = new AMap.InfoWindow({ offset: new AMap.Pixel(0, -16), anchor: 'bottom-center', isCustom: false })

  // 点地图空白处关闭弹窗；300ms 内刚点过标记的不算（避免点了标记又被关掉）
  map.on('click', () => {
    if (Date.now() - lastMarkerClick < 300) return
    if (info) info.close()
    map.setStatus({ scrollWheel: true })
  })

  sites.value.forEach(s => {
    const n = s.relicCount || 0
    const size = n >= 4 ? 22 : n >= 2 ? 18 : 14
    const el = document.createElement('div')
    el.style.cssText = `width:${size}px;height:${size}px;border-radius:50%;background:#a83232;border:2px solid #fff;box-shadow:0 2px 6px rgba(0,0,0,.35);cursor:pointer`
    const marker = new AMap.Marker({
      position: new AMap.LngLat(Number(s.lng), Number(s.lat)),
      content: el,
      offset: new AMap.Pixel(-size / 2, -size / 2),
      zIndex: 100 + n,
      bubble: true
    })
    marker.on('click', () => { activeId.value = s.id; lastMarkerClick = Date.now(); openInfo(s) })
    map.add(marker)
    markers.set(s.id, marker)
  })

  // 从文物详情页跳过来时，直接定位到该出土地
  const qid = Number(route.query.siteId)
  if (qid) {
    const s = sites.value.find(x => x.id === qid)
    if (s) focusSite(s)
  }
})

onBeforeUnmount(() => {
  if (map) { map.destroy(); map = null }
})
</script>

<style scoped>
.map-page { display: flex; height: calc(100vh - 68px); background: #f7f3ea; }
.side {
  width: 350px; flex: none; display: flex; flex-direction: column;
  background: #fff; border-right: 1px solid var(--ly-line); overflow: hidden;
}
.side-head { padding: 18px 18px 10px; }
.side-head h2 { margin: 0 0 4px; font-family: "Songti SC", serif; font-size: 19px; color: var(--ly-red); letter-spacing: 1px; }
.side-head p { margin: 0; font-size: 12px; color: var(--ly-muted); }
.side-search { padding: 4px 14px 12px; border-bottom: 1px solid var(--ly-line); }
.side-list { flex: 1; overflow: auto; padding: 6px 8px 16px; }
.site-row { padding: 10px 12px; border-radius: 8px; cursor: pointer; transition: .16s; }
.site-row:hover, .site-row.active { background: #f7f1e6; }
.site-main { display: flex; align-items: center; justify-content: space-between; }
.site-name { font-size: 14px; color: #2f2f2f; }
.site-count { font-size: 11px; background: var(--ly-red); color: #fff; border-radius: 9px; padding: 1px 7px; }
.site-tags { display: flex; gap: 6px; margin-top: 4px; font-size: 11px; color: var(--ly-muted); }
.site-tags .names { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.map-wrap { flex: 1; position: relative; }
.map { width: 100%; height: 100%; }
.map-mask { position: absolute; inset: 0; background: #f7f3ea; }

@media (max-width: 768px) {
  .map-page { flex-direction: column; height: auto; }
  .side { width: 100%; max-height: 46vh; border-right: none; border-bottom: 1px solid var(--ly-line); }
  .map-wrap { height: 54vh; }
}
</style>

<style>
/* 高德 InfoWindow 的内容会被插到 body 下，组件 scoped 样式管不到，必须写成全局 */
.iw { width: 320px; max-height: 360px; overflow: auto; font-family: "Microsoft YaHei", sans-serif; }
.iw h3 { margin: 0 0 4px; font-size: 15px; color: #7a1c1c; letter-spacing: 1px; }
.iw-meta { font-size: 12px; color: #8a8378; margin-bottom: 8px; padding-bottom: 8px; border-bottom: 1px dashed #e6ddcd; }
.iw-item { padding: 9px 0; border-top: 1px solid #f0ebe0; }
.iw-item:first-of-type { border-top: none; }
.iw-item a { display: flex; gap: 10px; text-decoration: none; color: inherit; }
.iw-item a:hover b { color: #a83232; }
.iw-cover { width: 52px; height: 52px; flex: none; object-fit: contain; background: #f4efe4; border-radius: 6px; }
.iw-txt { min-width: 0; flex: 1; }
.iw-txt b { font-size: 13.5px; color: #2f2f2f; transition: color .15s; }
.iw-txt span { font-size: 11.5px; color: #a08d6e; margin-left: 6px; background: #f8f2e6; padding: 1px 7px; border-radius: 9px; }
.iw-txt p { margin: 4px 0 0; font-size: 12px; line-height: 1.55; color: #7b7469; display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; }
.amap-info-content { border-radius: 8px; padding: 12px 14px; }
</style>
