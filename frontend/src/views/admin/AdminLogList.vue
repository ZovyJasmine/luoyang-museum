<template>
  <div class="page">
    <div class="stats">
      <div class="stat"><span class="num">{{ overview.total }}</span><span class="label">累计操作记录</span></div>
      <div class="stat"><span class="num">{{ overview.today }}</span><span class="label">今日操作</span></div>
    </div>

    <div class="toolbar">
      <el-select v-model="query.module" placeholder="全部模块" clearable class="sel" @change="reload">
        <el-option v-for="m in MODULES" :key="m" :label="m" :value="m" />
      </el-select>
      <el-input v-model="query.keyword" placeholder="搜索操作人 / 对象 / 说明" clearable class="kw"
                @keyup.enter="reload" @clear="reload">
        <template #prefix><el-icon><Search /></el-icon></template>
      </el-input>
      <el-date-picker v-model="range" type="daterange" value-format="YYYY-MM-DD"
                      start-placeholder="开始日期" end-placeholder="结束日期"
                      range-separator="至" class="date" @change="reload" />
      <el-button type="primary" @click="reload">查询</el-button>
      <el-button @click="resetQuery">重置</el-button>
    </div>

    <el-table v-loading="loading" :data="rows" stripe style="width: 100%">
      <el-table-column prop="createTime" label="时间" width="165" />
      <el-table-column label="操作人" width="200">
        <template #default="{ row }">
          <div class="op-cell">
            <span class="op-name">{{ row.operatorName || '—' }}</span>
            <el-tag size="small" effect="plain" :type="row.operatorRole === 'EDITOR' ? 'warning' : 'danger'">
              {{ roleLabel(row.operatorRole) }}
            </el-tag>
          </div>
        </template>
      </el-table-column>
      <el-table-column prop="module" label="模块" width="90">
        <template #default="{ row }">
          <el-tag size="small" :type="moduleType(row.module)">{{ row.module }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="action" label="动作" width="110" />
      <el-table-column prop="target" label="操作对象" min-width="200" show-overflow-tooltip />
      <el-table-column prop="detail" label="说明" min-width="200" show-overflow-tooltip>
        <template #default="{ row }">
          <span v-if="row.detail">{{ row.detail }}</span>
          <span v-else class="muted">—</span>
        </template>
      </el-table-column>
      <el-table-column prop="ip" label="来源 IP" width="130">
        <template #default="{ row }">{{ row.ip || '—' }}</template>
      </el-table-column>
    </el-table>

    <div class="pager">
      <el-pagination
        v-model:current-page="query.page"
        v-model:page-size="query.size"
        :page-sizes="[20, 50, 100]"
        :total="total"
        layout="total, sizes, prev, pager, next"
        background
        @current-change="load"
        @size-change="reload"
      />
    </div>
  </div>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { adminLogOverview, adminLogs } from '@/api'

const MODULES = ['登录', '用户', '文物', '分类', '管理员']
const rows = ref([])
const total = ref(0)
const loading = ref(true)
const range = ref([])
const overview = reactive({ total: 0, today: 0 })
const query = reactive({ page: 1, size: 20, module: '', keyword: '' })

const MODULE_TYPE = { 登录: 'info', 用户: 'danger', 文物: 'primary', 分类: 'success', 管理员: 'warning' }

function moduleType(m) {
  return MODULE_TYPE[m] || 'info'
}

function roleLabel(r) {
  if (r === 'EDITOR') return '内容管理员'
  if (r === 'ADMIN' || r === 'SUPER') return '超级管理员'
  return '—'
}

async function load() {
  loading.value = true
  try {
    const d = await adminLogs({
      page: query.page,
      size: query.size,
      module: query.module || undefined,
      keyword: query.keyword.trim() || undefined,
      start: range.value?.[0] || undefined,
      end: range.value?.[1] || undefined
    })
    rows.value = d.records || []
    total.value = d.total || 0
  } catch (e) {
    ElMessage.error(e.message)
  } finally {
    loading.value = false
  }
}

async function loadOverview() {
  try {
    Object.assign(overview, await adminLogOverview())
  } catch (e) {
    // 概览失败不影响列表
  }
}

function reload() {
  query.page = 1
  load()
  loadOverview()
}

function resetQuery() {
  query.module = ''
  query.keyword = ''
  range.value = []
  reload()
}

onMounted(() => {
  load()
  loadOverview()
})
</script>

<style scoped>
.stats { display: grid; grid-template-columns: repeat(2, 220px); gap: 12px; margin-bottom: 16px; }
.stat {
  background: #fff; border: 1px solid var(--ly-line); border-radius: 10px;
  padding: 14px 16px; display: flex; flex-direction: column; gap: 4px;
}
.stat .num { font-size: 24px; font-weight: 600; color: var(--ly-red); font-family: "Songti SC", serif; }
.stat .label { font-size: 12px; color: var(--ly-muted); }

.toolbar { display: flex; gap: 10px; align-items: center; margin-bottom: 12px; flex-wrap: wrap; }
.sel { width: 120px; }
.kw { width: 250px; }
.date { width: 260px; }
.pager { display: flex; justify-content: flex-end; margin-top: 16px; }
.muted { color: #bbb; }
.op-cell { display: flex; align-items: center; gap: 6px; white-space: nowrap; }
.op-name { font-family: Consolas, monospace; }
</style>
