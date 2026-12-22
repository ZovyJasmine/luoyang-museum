<template>
  <div class="page">
    <!-- 统计卡片：让管理员一眼看到用户规模和角色分布 -->
    <div class="stats">
      <div class="stat">
        <span class="num">{{ stats.total }}</span>
        <span class="label">注册用户</span>
      </div>
      <div class="stat ok">
        <span class="num">{{ stats.active }}</span>
        <span class="label">正常账号</span>
      </div>
      <div class="stat danger">
        <span class="num">{{ stats.disabled }}</span>
        <span class="label">已禁用</span>
      </div>
      <div class="stat role">
        <span class="num">{{ stats.admin + stats.editor }}</span>
        <span class="label">管理角色（超管 {{ stats.admin }} / 内容 {{ stats.editor }}）</span>
      </div>
    </div>

    <div class="toolbar">
      <el-input v-model="query.keyword" placeholder="搜索用户名 / 昵称 / 邮箱" clearable class="kw"
                @keyup.enter="reload" @clear="reload">
        <template #prefix><el-icon><Search /></el-icon></template>
      </el-input>
      <el-select v-model="query.role" placeholder="全部角色" clearable class="sel" @change="reload">
        <el-option v-for="r in ROLES" :key="r.value" :label="r.label" :value="r.value" />
      </el-select>
      <el-select v-model="query.status" placeholder="全部状态" clearable class="sel" @change="reload">
        <el-option label="正常" :value="1" />
        <el-option label="已禁用" :value="0" />
      </el-select>
      <el-button type="primary" @click="reload">查询</el-button>
      <el-button @click="resetQuery">重置</el-button>
      <div class="spacer"></div>
      <el-button plain :loading="exporting" @click="exportCsv">导出 CSV</el-button>
    </div>

    <!-- 勾选后才出现的批量操作条 -->
    <div v-if="selection.length" class="batch">
      <span>已选择 <b>{{ selection.length }}</b> 个用户</span>
      <el-button size="small" type="success" plain @click="batchStatus(1)">批量启用</el-button>
      <el-button size="small" type="warning" plain @click="batchStatus(0)">批量禁用</el-button>
      <el-popconfirm title="将删除所选用户及其收藏、行为记录，确定吗？" width="280" @confirm="batchDelete">
        <template #reference><el-button size="small" type="danger" plain>批量删除</el-button></template>
      </el-popconfirm>
      <el-button size="small" link @click="tableRef?.clearSelection()">取消选择</el-button>
    </div>

    <el-table ref="tableRef" v-loading="loading" :data="rows" stripe style="width: 100%"
              @selection-change="onSelectionChange">
      <el-table-column type="selection" width="44" />
      <el-table-column prop="id" label="ID" width="62" />
      <el-table-column prop="username" label="用户名" min-width="110" show-overflow-tooltip />
      <el-table-column prop="nickname" label="昵称" min-width="100" show-overflow-tooltip>
        <template #default="{ row }">
          <span v-if="row.nickname">{{ row.nickname }}</span>
          <span v-else class="muted">—</span>
        </template>
      </el-table-column>
      <el-table-column prop="email" label="邮箱" min-width="165" show-overflow-tooltip>
        <template #default="{ row }">
          <span v-if="row.email">{{ row.email }}</span>
          <span v-else class="muted">未绑定</span>
        </template>
      </el-table-column>
      <el-table-column label="角色" width="150">
        <template #default="{ row }">
          <!-- 直接在下拉里改角色，改完立即生效（该用户旧登录态会失效） -->
          <el-select :model-value="row.role || 'USER'" size="small" class="role-sel"
                     @change="(v) => changeRole(row, v)">
            <el-option v-for="r in ROLES" :key="r.value" :label="r.label" :value="r.value">
              <span :class="'opt-' + r.type">{{ r.label }}</span>
            </el-option>
          </el-select>
        </template>
      </el-table-column>
      <el-table-column prop="favoriteCount" label="收藏" width="62" align="center" />
      <el-table-column prop="behaviorCount" label="行为" width="62" align="center" />
      <el-table-column label="最近登录" width="150">
        <template #default="{ row }">
          <span v-if="row.lastLoginTime">{{ row.lastLoginTime }}</span>
          <span v-else class="muted">从未登录</span>
        </template>
      </el-table-column>
      <el-table-column label="状态" width="80">
        <template #default="{ row }">
          <el-switch :model-value="row.status === 1" size="small"
                     @change="(v) => changeStatus(row, v)" />
        </template>
      </el-table-column>
      <el-table-column label="操作" width="215" fixed="right">
        <template #default="{ row }">
          <div class="ops">
            <el-button link type="primary" @click="openDetail(row)">详情</el-button>
            <el-button link type="primary" @click="resetPwd(row)">重置密码</el-button>
            <el-popconfirm title="删除后不可恢复，确定删除该用户吗？" @confirm="remove(row)">
              <template #reference><el-button link type="danger">删除</el-button></template>
            </el-popconfirm>
          </div>
        </template>
      </el-table-column>
    </el-table>

    <div class="pager">
      <el-pagination
        v-model:current-page="query.page"
        v-model:page-size="query.size"
        :page-sizes="[10, 20, 50]"
        :total="total"
        layout="total, sizes, prev, pager, next"
        background
        @current-change="load"
        @size-change="reload"
      />
    </div>

    <!-- 用户详情抽屉：资料、统计、备注都能在这里改 -->
    <el-drawer v-model="drawer.visible" title="用户详情" size="440px">
      <div v-if="drawer.data" class="detail">
        <div class="detail-head">
          <div class="avatar">{{ (drawer.data.nickname || drawer.data.username || '?').slice(0, 1) }}</div>
          <div>
            <h3>{{ drawer.data.nickname || drawer.data.username }}</h3>
            <p class="sub">@{{ drawer.data.username }} · {{ roleLabel(drawer.data.role) }}</p>
          </div>
        </div>

        <div class="detail-stats">
          <div><b>{{ drawer.data.favoriteCount }}</b><span>收藏</span></div>
          <div><b>{{ drawer.data.behaviorCount }}</b><span>行为记录</span></div>
          <div><b>{{ drawer.data.chatSessionCount }}</b><span>对话会话</span></div>
          <div><b>{{ drawer.data.loginCount || 0 }}</b><span>累计登录</span></div>
        </div>

        <el-descriptions :column="1" border size="small" class="desc">
          <el-descriptions-item label="注册时间">{{ drawer.data.createTime || '—' }}</el-descriptions-item>
          <el-descriptions-item label="最近登录">{{ drawer.data.lastLoginTime || '从未登录' }}</el-descriptions-item>
          <el-descriptions-item label="账号状态">
            <el-tag :type="drawer.data.status === 1 ? 'success' : 'danger'" size="small">
              {{ drawer.data.status === 1 ? '正常' : '已禁用' }}
            </el-tag>
          </el-descriptions-item>
        </el-descriptions>

        <el-form label-width="60px" class="edit-form">
          <el-form-item label="昵称">
            <el-input v-model="drawer.form.nickname" maxlength="50" placeholder="用户昵称" />
          </el-form-item>
          <el-form-item label="邮箱">
            <el-input v-model="drawer.form.email" maxlength="100" placeholder="用于找回密码" />
          </el-form-item>
          <el-form-item label="备注">
            <el-input v-model="drawer.form.remark" type="textarea" :rows="3" maxlength="200"
                      show-word-limit placeholder="例如：负责展陈内容，2026-12 授予内容管理员" />
          </el-form-item>
          <el-form-item>
            <el-button type="primary" :loading="drawer.saving" @click="saveDetail">保存修改</el-button>
          </el-form-item>
        </el-form>
      </div>
    </el-drawer>

    <el-dialog v-model="pwdDialog.visible" title="密码已重置" width="380px" align-center>
      <p class="pwd-tip">请把下面的新密码告知用户，关闭后无法再查看：</p>
      <div class="pwd-box">{{ pwdDialog.password }}</div>
      <template #footer>
        <el-button @click="copyPwd">复制密码</el-button>
        <el-button type="primary" @click="pwdDialog.visible = false">知道了</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  adminBatchUserStatus, adminDeleteUser, adminExportUsers, adminResetUserPassword,
  adminUpdateUserProfile, adminUpdateUserRole, adminUserDetail, adminUserStats,
  adminUserStatus, adminUsers
} from '@/api'

const ROLES = [
  { value: 'USER', label: '普通用户', type: 'info' },
  { value: 'EDITOR', label: '内容管理员', type: 'warning' },
  { value: 'ADMIN', label: '超级管理员', type: 'danger' }
]

const rows = ref([])
const total = ref(0)
const loading = ref(true)
const exporting = ref(false)
const tableRef = ref(null)
const selection = ref([])
const stats = reactive({ total: 0, active: 0, disabled: 0, editor: 0, admin: 0 })
const query = reactive({ page: 1, size: 10, keyword: '', role: '', status: '' })
const pwdDialog = reactive({ visible: false, password: '' })
const drawer = reactive({
  visible: false, saving: false, data: null,
  form: { nickname: '', email: '', remark: '' }
})

function params() {
  return {
    page: query.page,
    size: query.size,
    keyword: query.keyword.trim() || undefined,
    role: query.role || undefined,
    status: query.status === '' || query.status === null ? undefined : query.status
  }
}

async function load() {
  loading.value = true
  try {
    const d = await adminUsers(params())
    rows.value = d.records || []
    total.value = d.total || 0
  } catch (e) {
    ElMessage.error(e.message)
  } finally {
    loading.value = false
  }
}

async function loadStats() {
  try {
    Object.assign(stats, await adminUserStats())
  } catch (e) {
    // 统计失败不影响列表使用
  }
}

function reload() {
  query.page = 1
  load()
  loadStats()
}

function resetQuery() {
  query.keyword = ''
  query.role = ''
  query.status = ''
  reload()
}

function onSelectionChange(list) {
  selection.value = list
}

function roleLabel(v) {
  return (ROLES.find((r) => r.value === v) || ROLES[0]).label
}

async function changeRole(row, role) {
  if (role === row.role) return
  const label = roleLabel(role)
  try {
    await ElMessageBox.confirm(
      `确定把「${row.username}」设为${label}吗？${role === 'USER' ? '该账号将无法进入后台。' : '该账号可以用自己的账号密码登录后台。'}`,
      '修改角色',
      { type: 'warning', confirmButtonText: '确定', cancelButtonText: '取消' }
    )
  } catch (e) {
    return
  }
  try {
    await adminUpdateUserRole(row.id, role)
    ElMessage.success('角色已更新，该用户需要重新登录生效')
    load()
    loadStats()
  } catch (e) {
    ElMessage.error(e.message)
    load()
  }
}

async function changeStatus(row, enable) {
  const next = enable ? 1 : 0
  try {
    await adminUserStatus(row.id, next)
    row.status = next
    ElMessage.success(next === 1 ? '已启用' : '已禁用，该用户登录态同时失效')
    loadStats()
  } catch (e) {
    ElMessage.error(e.message)
    load()
  }
}

async function batchStatus(status) {
  const ids = selection.value.map((r) => r.id)
  if (!ids.length) return
  try {
    const d = await adminBatchUserStatus(ids, status)
    ElMessage.success(`已${status === 1 ? '启用' : '禁用'} ${d.done} 个账号`)
    tableRef.value?.clearSelection()
    load()
    loadStats()
  } catch (e) {
    ElMessage.error(e.message)
  }
}

async function batchDelete() {
  const ids = selection.value.map((r) => r.id)
  if (!ids.length) return
  let done = 0
  for (const id of ids) {
    try {
      await adminDeleteUser(id)
      done++
    } catch (e) {
      ElMessage.warning(`ID ${id} 删除失败：${e.message}`)
    }
  }
  ElMessage.success(`已删除 ${done} 个账号`)
  tableRef.value?.clearSelection()
  load()
  loadStats()
}

async function openDetail(row) {
  drawer.data = null
  drawer.visible = true
  try {
    const d = await adminUserDetail(row.id)
    drawer.data = d
    drawer.form.nickname = d.nickname || ''
    drawer.form.email = d.email || ''
    drawer.form.remark = d.remark || ''
  } catch (e) {
    ElMessage.error(e.message)
    drawer.visible = false
  }
}

async function saveDetail() {
  if (!drawer.data) return
  drawer.saving = true
  try {
    await adminUpdateUserProfile(drawer.data.id, { ...drawer.form })
    ElMessage.success('已保存')
    drawer.visible = false
    load()
  } catch (e) {
    ElMessage.error(e.message)
  } finally {
    drawer.saving = false
  }
}

async function resetPwd(row) {
  try {
    const d = await adminResetUserPassword(row.id)
    pwdDialog.password = d.password
    pwdDialog.visible = true
  } catch (e) {
    ElMessage.error(e.message)
  }
}

async function copyPwd() {
  try {
    await navigator.clipboard.writeText(pwdDialog.password)
    ElMessage.success('已复制')
  } catch (e) {
    ElMessage.warning('复制失败，请手动选中')
  }
}

async function remove(row) {
  try {
    await adminDeleteUser(row.id)
    ElMessage.success('已删除')
    load()
    loadStats()
  } catch (e) {
    ElMessage.error(e.message)
  }
}

async function exportCsv() {
  exporting.value = true
  try {
    const blob = await adminExportUsers(params())
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `用户列表-${new Date().toISOString().slice(0, 10)}.csv`
    a.click()
    URL.revokeObjectURL(url)
    ElMessage.success('已导出当前筛选结果')
  } catch (e) {
    ElMessage.error(e.message)
  } finally {
    exporting.value = false
  }
}

onMounted(() => {
  load()
  loadStats()
})
</script>

<style scoped>
.stats { display: grid; grid-template-columns: repeat(4, 1fr); gap: 12px; margin-bottom: 16px; }
.stat {
  background: #fff; border: 1px solid var(--ly-line); border-radius: 10px;
  padding: 14px 16px; display: flex; flex-direction: column; gap: 4px;
}
.stat .num { font-size: 24px; font-weight: 600; color: #2b201c; font-family: "Songti SC", serif; }
.stat .label { font-size: 12px; color: var(--ly-muted); }
.stat.ok .num { color: #3f8f5a; }
.stat.danger .num { color: #c0453f; }
.stat.role .num { color: var(--ly-red); }

.toolbar { display: flex; gap: 10px; align-items: center; margin-bottom: 12px; flex-wrap: wrap; }
.kw { width: 250px; }
.sel { width: 130px; }
.spacer { flex: 1; }

.batch {
  display: flex; align-items: center; gap: 10px; margin-bottom: 10px;
  padding: 8px 14px; background: #fdf6e9; border: 1px dashed #e0cfa8;
  border-radius: 8px; font-size: 13px; color: #6d6459;
}
.batch b { color: var(--ly-red); }

.role-sel { width: 120px; }
.opt-info { color: #8a8378; }
.opt-warning { color: #b8860b; }
.opt-danger { color: #c0453f; }

.ops { display: flex; align-items: center; gap: 2px; white-space: nowrap; }
.pager { display: flex; justify-content: flex-end; margin-top: 16px; }
.muted { color: #bbb; }

.detail-head { display: flex; align-items: center; gap: 12px; margin-bottom: 16px; }
.avatar {
  width: 44px; height: 44px; border-radius: 50%; background: var(--ly-red);
  color: #fff; display: flex; align-items: center; justify-content: center;
  font-size: 18px; font-family: "Songti SC", serif;
}
.detail-head h3 { margin: 0; font-size: 16px; }
.detail-head .sub { margin: 2px 0 0; font-size: 12px; color: var(--ly-muted); }
.detail-stats { display: grid; grid-template-columns: repeat(4, 1fr); gap: 8px; margin-bottom: 16px; }
.detail-stats div {
  background: #faf5ea; border-radius: 8px; padding: 10px 6px; text-align: center;
}
.detail-stats b { display: block; font-size: 18px; color: var(--ly-red); }
.detail-stats span { font-size: 11px; color: var(--ly-muted); }
.desc { margin-bottom: 18px; }
.edit-form { margin-top: 4px; }

.pwd-tip { font-size: 13px; color: #6d6459; margin: 0 0 10px; }
.pwd-box {
  font-family: Consolas, monospace; font-size: 22px; letter-spacing: 3px;
  text-align: center; padding: 14px; background: #faf5ea;
  border-radius: 8px; color: var(--ly-red);
}
</style>
