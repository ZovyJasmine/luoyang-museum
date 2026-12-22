<template>
  <div class="container tl-page">
    <h1 class="section-title">文物时间轴</h1>
    <div class="section-sub">共 {{ total }} 件馆藏 · 可切换朝代、出土年份、文物分类三种视角</div>

    <div class="mode-switch">
      <el-radio-group v-model="mode">
        <el-radio-button value="dynasty">按朝代</el-radio-button>
        <el-radio-button value="year">按出土年份</el-radio-button>
        <el-radio-button value="category">按文物分类</el-radio-button>
      </el-radio-group>
    </div>

    <div v-loading="loading" class="track-wrap card">
      <div ref="trackRef" class="track">
        <div class="track-inner">
          <div
            v-for="g in groups"
            :key="g.id"
            class="node"
            :class="{ active: activeId === g.id }"
            @click="select(g)"
          >
            <span class="dot"></span>
            <span class="era">{{ g.name }}</span>
            <span class="cnt">{{ g.items.length }}</span>
          </div>
        </div>
      </div>
    </div>

    <div v-if="canScroll" class="track-hint">轴线较长，可左右拖动查看全部节点</div>

    <div class="cur-head">
      <h2 class="section-title">{{ current?.name || '全部' }}{{ mode === 'year' && current && current.name !== '其他' ? ' 年' : '' }}</h2>
      <span class="muted">{{ currentItems.length }} 件</span>
    </div>

    <div class="grid">
      <RelicCard v-for="r in currentItems" :key="r.id" :relic="r" />
    </div>
    <el-empty v-if="!loading && !currentItems.length" :description="emptyText" />
  </div>
</template>
<script setup>
import { computed, nextTick, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import RelicCard from '@/components/RelicCard.vue'
import { getCategories, getRelics } from '@/api'

const loading = ref(true)
const relics = ref([])
const dynasties = ref([])
const categories = ref([])
const modeParam = new URLSearchParams(location.search).get('mode')
const mode = ref(['dynasty', 'year', 'category'].includes(modeParam) ? modeParam : 'dynasty')
const activeId = ref(null)

// 轴线是否超出容器宽度：只有真的需要滚动时才显示提示文字
const trackRef = ref(null)
const canScroll = ref(false)
function syncOverflow() {
  const el = trackRef.value
  canScroll.value = !!el && el.scrollWidth > el.clientWidth + 4
}

const total = computed(() => relics.value.length)

// 不同轴向下的空状态文案，避免都提示「该朝代暂无藏品」
const emptyText = computed(
  () => ({ dynasty: '该朝代暂无藏品', year: '该年份暂无藏品', category: '该分类暂无藏品' }[mode.value] || '暂无藏品')
)

function groupBy(keyFn) {
  const map = new Map()
  relics.value.forEach((r) => {
    const k = keyFn(r) || '其他'
    if (!map.has(k)) map.set(k, [])
    map.get(k).push(r)
  })
  return map
}

const groups = computed(() => {
  if (mode.value === 'year') {
    // 出土年份：取开头四位数字，没有年份的归入「其他」并排最后
    const map = groupBy((r) => {
      const m = String(r.unearthedYear || '').match(/\d{4}/)
      return m ? m[0] : '其他'
    })
    return [...map.entries()]
      .map(([name, items]) => ({ id: name, name, items, isOther: name === '其他' }))
      .sort((a, b) => {
        if (a.isOther) return 1
        if (b.isOther) return -1
        return Number(a.name) - Number(b.name)
      })
  }

  if (mode.value === 'category') {
    const map = groupBy((r) => r.categoryName)
    return categories.value
      .filter((c) => map.has(c.name))
      .map((c) => ({ id: c.id, name: c.name, sortNo: c.sortNo, items: map.get(c.name) }))
      .sort((a, b) => (a.sortNo || 0) - (b.sortNo || 0))
  }

  // 朝代（默认）
  const map = groupBy((r) => r.dynastyName)
  return dynasties.value
    .filter((d) => map.has(d.name))
    .map((d) => ({ id: d.id, name: d.name, sortNo: d.sortNo, items: map.get(d.name) }))
    .sort((a, b) => (a.sortNo || 0) - (b.sortNo || 0))
})

const current = computed(() => groups.value.find((g) => g.id === activeId.value) || null)
const currentItems = computed(() => (current.value ? current.value.items : []))

function select(g) {
  activeId.value = g.id
}

// 切换轴线时自动选中第一个节点
watch(groups, async (list) => {
  if (list.length && !list.some((g) => g.id === activeId.value)) {
    activeId.value = list[0].id
  }
  // 等 DOM 更新后再判断轴线是否需要横向滚动
  await nextTick()
  syncOverflow()
})

onMounted(() => {
  window.addEventListener('resize', syncOverflow)
})

onBeforeUnmount(() => {
  window.removeEventListener('resize', syncOverflow)
})

onMounted(async () => {
  try {
    const [dyn, cat, page] = await Promise.all([
      getCategories('dynasty'),
      getCategories('category'),
      getRelics({ page: 1, size: 100 })
    ])
    dynasties.value = dyn || []
    categories.value = cat || []
    relics.value = page.records || []
    if (groups.value.length) activeId.value = groups.value[0].id
    await nextTick()
    syncOverflow()
  } finally {
    loading.value = false
  }
})
</script>

<style scoped>
.tl-page { padding-top: 30px; }

.mode-switch { margin: 4px 0 16px; }

.track-wrap { padding: 18px 20px 8px; margin-bottom: 26px; overflow: hidden; }
.track { overflow-x: auto; padding-bottom: 6px; }
/* 轴线放在内容层内部，宽度随节点数量伸缩，避免最后一件之后拖出一截空线 */
.track-inner { display: flex; gap: 4px; width: max-content; position: relative; padding-bottom: 6px; }
.track-inner::before {
  content: '';
  position: absolute; left: 41px; right: 41px; top: 9px;
  height: 2px; background: linear-gradient(90deg, #e3d8c3, #d9c9a8, #e3d8c3);
}
.track::-webkit-scrollbar { height: 6px; }
.track::-webkit-scrollbar-thumb { background: #e0d5c1; border-radius: 3px; }

.node {
  flex: none; width: 82px; text-align: center; cursor: pointer;
  padding-top: 24px; position: relative; z-index: 1; border-radius: 8px; transition: background .18s;
}
.node:hover { background: #faf5ea; }
.node .dot {
  position: absolute; top: 4px; left: 50%; transform: translateX(-50%);
  width: 13px; height: 13px; border-radius: 50%;
  background: #fff; border: 2px solid #c9b48c; transition: .18s;
}
.node.active .dot {
  background: var(--ly-red); border-color: var(--ly-red);
  box-shadow: 0 0 0 4px rgba(122, 28, 28, .14);
}
.node .era { display: block; font-family: "Songti SC", serif; font-size: 14px; color: #3a3a3a; }
.node.active .era { color: var(--ly-red); font-weight: 600; }
.node .cnt { display: block; font-size: 11px; color: #a08d6e; margin-top: 2px; }

.track-hint { font-size: 12px; color: #a08d6e; margin: -14px 0 14px 2px; }

.cur-head { display: flex; align-items: baseline; gap: 10px; margin-bottom: 14px; }
.cur-head .section-title { margin: 0; }
.grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 18px; }

@media (max-width: 992px) { .grid { grid-template-columns: repeat(2, 1fr); } }
</style>
