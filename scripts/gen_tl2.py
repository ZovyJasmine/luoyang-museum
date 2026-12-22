p = r"D:\毕业设计\frontend\src\views\TimelineView.vue"
part = """<script setup>
import { computed, onMounted, ref } from 'vue'
import RelicCard from '@/components/RelicCard.vue'
import { getCategories, getRelics } from '@/api'

const loading = ref(true)
const relics = ref([])
const dynasties = ref([])
const activeId = ref(null)

const total = computed(() => relics.value.length)

// 按朝代分组，只保留有藏品的朝代，避免时间轴上一堆空节点
const groups = computed(() => {
  const map = new Map()
  relics.value.forEach(r => {
    const key = r.dynastyName || '其他'
    if (!map.has(key)) map.set(key, [])
    map.get(key).push(r)
  })
  return dynasties.value
    .filter(d => map.has(d.name))
    .map(d => ({ id: d.id, name: d.name, sortNo: d.sortNo, items: map.get(d.name) }))
    .sort((a, b) => (a.sortNo || 0) - (b.sortNo || 0))
})

const current = computed(() => groups.value.find(g => g.id === activeId.value) || null)
const currentItems = computed(() => current.value ? current.value.items : [])

function select(g) {
  activeId.value = g.id
}

onMounted(async () => {
  try {
    const [dyn, page] = await Promise.all([
      getCategories('dynasty'),
      getRelics({ page: 1, size: 100 })
    ])
    dynasties.value = dyn || []
    relics.value = page.records || []
    if (groups.value.length) activeId.value = groups.value[0].id
  } finally {
    loading.value = false
  }
})
</script>

<style scoped>
.tl-page { padding-top: 30px; }

.track-wrap { position: relative; padding: 18px 20px 8px; margin-bottom: 26px; overflow: hidden; }
.track-wrap::before {
  content: '';
  position: absolute; left: 30px; right: 30px; top: 46px;
  height: 2px; background: linear-gradient(90deg, #e3d8c3, #d9c9a8, #e3d8c3);
}
.track { display: flex; gap: 4px; overflow-x: auto; position: relative; z-index: 1; padding-bottom: 6px; }
.track::-webkit-scrollbar { height: 6px; }
.track::-webkit-scrollbar-thumb { background: #e0d5c1; border-radius: 3px; }

.node {
  flex: none; width: 82px; text-align: center; cursor: pointer;
  padding-top: 24px; position: relative; border-radius: 8px; transition: background .18s;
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

.cur-head { display: flex; align-items: baseline; gap: 10px; margin-bottom: 14px; }
.cur-head .section-title { margin: 0; }
.grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 18px; }

@media (max-width: 992px) { .grid { grid-template-columns: repeat(2, 1fr); } }
</style>
"""
open(p, "a", encoding="utf-8", newline="").write(part)
print("脚本与样式已追加")