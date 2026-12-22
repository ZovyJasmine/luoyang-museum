<template>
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
import { getCategories, getRelics, userBehavior } from '@/api'
import { userStore } from '@/stores/user'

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
  // 只在筛选条件变化时记录，翻页不重复记
  if (userStore.token && (query.keyword || query.dynastyId || query.categoryId)) {
    userBehavior({
      type: 'search',
      keyword: query.keyword || null,
      dynastyId: query.dynastyId || null,
      categoryId: query.categoryId || null
    }).catch(() => {})
  }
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
