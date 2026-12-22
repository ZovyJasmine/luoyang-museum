<template>
  <div class="page">
    <div class="toolbar">
      <el-input v-model="query.keyword" placeholder="搜索名称或编号" clearable class="kw" @keyup.enter="reload" @clear="reload">
        <template #prefix><el-icon><Search /></el-icon></template>
      </el-input>
      <el-select v-model="query.status" placeholder="全部状态" clearable class="st" @change="reload">
        <el-option label="已上架" :value="1" />
        <el-option label="草稿" :value="0" />
      </el-select>
      <el-button type="primary" @click="reload">查询</el-button>
      <div class="spacer"></div>
      <el-button type="primary" @click="$router.push('/admin/relics/new')">
        <el-icon><Plus /></el-icon> 新增文物
      </el-button>
    </div>

    <el-table v-loading="loading" :data="rows" stripe style="width: 100%">
      <el-table-column label="封面" width="86">
        <template #default="{ row }">
          <img :src="row.coverUrl || '/uploads/placeholder.svg'" class="thumb" alt="" />
        </template>
      </el-table-column>
      <el-table-column prop="name" label="名称" min-width="150" show-overflow-tooltip />
      <el-table-column prop="relicNo" label="编号" width="130" />
      <el-table-column prop="dynastyName" label="朝代" width="90" />
      <el-table-column prop="categoryName" label="分类" width="100" />
      <el-table-column prop="levelName" label="级别" width="80">
        <template #default="{ row }">
          <el-tag v-if="row.levelName" size="small" type="warning" effect="plain">{{ row.levelName }}</el-tag>
          <span v-else class="muted">—</span>
        </template>
      </el-table-column>
      <el-table-column label="状态" width="90">
        <template #default="{ row }">
          <el-tag :type="row.status === 1 ? 'success' : 'info'" size="small">
            {{ row.status === 1 ? '已上架' : '草稿' }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="viewCount" label="浏览" width="80" align="center" />
      <el-table-column label="操作" width="200" fixed="right">
        <template #default="{ row }">
          <el-button link type="primary" @click="$router.push(`/admin/relics/${row.id}/edit`)">编辑</el-button>
          <el-button link :type="row.status === 1 ? 'warning' : 'success'" @click="toggle(row)">
            {{ row.status === 1 ? '下架' : '上架' }}
          </el-button>
          <el-popconfirm title="确定删除这件文物吗？" @confirm="remove(row)">
            <template #reference><el-button link type="danger">删除</el-button></template>
          </el-popconfirm>
        </template>
      </el-table-column>
    </el-table>

    <div class="pager">
      <el-pagination
        v-model:current-page="query.page"
        :page-size="query.size"
        :total="total"
        layout="prev, pager, next, total"
        background
        @current-change="load"
      />
    </div>
  </div>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { adminDeleteRelic, adminRelics, adminUpdateStatus } from '@/api'

const rows = ref([])
const total = ref(0)
const loading = ref(true)
const query = reactive({ page: 1, size: 10, keyword: '', status: null })

async function load() {
  loading.value = true
  try {
    const d = await adminRelics({
      page: query.page, size: query.size,
      keyword: query.keyword || undefined,
      status: query.status ?? undefined
    })
    rows.value = d.records || []
    total.value = d.total || 0
  } catch (e) {
    ElMessage.error(e.message)
  } finally {
    loading.value = false
  }
}

function reload() { query.page = 1; load() }

async function toggle(row) {
  try {
    await adminUpdateStatus(row.id, row.status === 1 ? 0 : 1)
    ElMessage.success('已更新状态')
    load()
  } catch (e) { ElMessage.error(e.message) }
}

async function remove(row) {
  try {
    await adminDeleteRelic(row.id)
    ElMessage.success('已删除')
    load()
  } catch (e) { ElMessage.error(e.message) }
}

onMounted(load)
</script>

<style scoped>
.toolbar { display: flex; gap: 10px; align-items: center; margin-bottom: 14px; flex-wrap: wrap; }
.kw { width: 240px; }
.st { width: 130px; }
.spacer { flex: 1; }
.thumb { width: 52px; height: 52px; object-fit: contain; background: #f4efe4; border-radius: 5px; }
.pager { display: flex; justify-content: flex-end; margin-top: 16px; }
.muted { color: #bbb; }
</style>
