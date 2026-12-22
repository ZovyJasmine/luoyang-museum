p = r"D:\毕业设计\frontend\src\views\TimelineView.vue"
s = open(p, encoding="utf-8").read()
start = s.index("<script setup>")
end = s.index("</script>") + len("</script>")
new = """<script setup>
import { computed, onMounted, ref, watch } from 'vue'
import RelicCard from '@/components/RelicCard.vue'
import { getCategories, getRelics } from '@/api'

const loading = ref(true)
const relics = ref([])
const dynasties = ref([])
const categories = ref([])
const mode = ref('dynasty')
const activeId = ref(null)

const total = computed(() => relics.value.length)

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
      const m = String(r.unearthedYear || '').match(/\\d{4}/)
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
watch(groups, (list) => {
  if (list.length && !list.some((g) => g.id === activeId.value)) {
    activeId.value = list[0].id
  }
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
  } finally {
    loading.value = false
  }
})
</script>"""
s = s[:start] + new + s[end:]

# 样式：加切换器
if ".mode-switch" not in s:
    s = s.replace(".tl-page { padding-top: 30px; }",
                  ".tl-page { padding-top: 30px; }" + chr(10) + chr(10) +
                  ".mode-switch { margin: 4px 0 16px; }", 1)
open(p, "w", encoding="utf-8", newline="").write(s)
print("script 已重写，支持三轴")