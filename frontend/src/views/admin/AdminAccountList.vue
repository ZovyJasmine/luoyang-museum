<template>
  <div class="page">
    <div class="toolbar">
      <el-input v-model="keyword" placeholder="搜索登录账号 / 昵称" clearable class="kw"
                @keyup.enter="reload" @clear="reload">
        <template #prefix><el-icon><Search /></el-icon></template>
      </el-input>
      <el-button type="primary" @click="reload">查询</el-button>
      <div class="spacer"></div>
      <el-button type="primary" plain @click="openCreate">新增账号</el-button>
    </div>

    <el-alert type="info" :closable="false" show-icon class="tip"
              title="超级管理员拥有全部权限；内容管理员只能管理文物、分类和查看数据看板，看不到用户与账号管理。" />

    <el-table v-loading="loading" :data="rows" stripe style="width: 100%">
      <el-table-column prop="id" label="ID" width="62" />
      <el-table-column prop="username" label="登录账号" min-width="130" />
      <el-table-column prop="nickname" label="昵称" min-width="120" />
      <el-table-column label="角色" width="130">
        <template #default="{ row }">
          <el-tag :type="row.role === 'SUPER' ? 'danger' : 'warning'" size="small" effect="plain">
            {{ row.role === 'SUPER' ? '超级管理员' : '内容管理员' }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column label="状态" width="80">
        <template #default="{ row }">
          <el-tag :type="row.status === 1 ? 'success' : 'danger'" size="small">
            {{ row.status === 1 ? '启用' : '禁用' }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="loginCount" label="登录次数" width="90" align="center" />
      <el-table-column label="最近登录" width="160">
        <template #default="{ row }">
          <span v-if="row.lastLoginTime">{{ row.lastLoginTime }}</span>
          <span v-else class="muted">从未登录</span>
        </template>
      </el-table-column>
      <el-table-column prop="createTime" label="创建时间" width="160" />
      <el-table-column label="操作" width="190" fixed="right">
        <template #default="{ row }">
          <div class="ops">
            <el-button link type="primary" @click="openEdit(row)">编辑</el-button>
            <el-button link type="primary" @click="resetPwd(row)">重置密码</el-button>
            <el-popconfirm title="删除后该账号立即无法登录，确定吗？" @confirm="remove(row)">
              <template #reference><el-button link type="danger">删除</el-button></template>
            </el-popconfirm>
          </div>
        </template>
      </el-table-column>
    </el-table>

    <div class="pager">
      <el-pagination
        v-model:current-page="page"
        :page-size="size"
        :total="total"
        layout="prev, pager, next, total"
        background
        @current-change="load"
      />
    </div>

    <!-- 新增 / 编辑 -->
    <el-dialog v-model="dialog.visible" :title="dialog.id ? '编辑账号' : '新增账号'" width="440px" align-center>
      <el-form label-width="80px">
        <el-form-item label="登录账号">
          <el-input v-model="dialog.form.username" :disabled="!!dialog.id" maxlength="50"
                    placeholder="3-50 个字符，创建后不可修改" />
        </el-form-item>
        <el-form-item :label="dialog.id ? '新密码' : '初始密码'">
          <el-input v-model="dialog.form.password" type="password" show-password maxlength="32"
                    :placeholder="dialog.id ? '留空表示不修改密码' : '至少 6 位'" />
        </el-form-item>
        <el-form-item label="昵称">
          <el-input v-model="dialog.form.nickname" maxlength="50" placeholder="显示在后台右上角" />
        </el-form-item>
        <el-form-item label="角色">
          <el-select v-model="dialog.form.role" style="width: 100%">
            <el-option label="超级管理员（全部权限）" value="SUPER" />
            <el-option label="内容管理员（不含用户管理）" value="EDITOR" />
          </el-select>
        </el-form-item>
        <el-form-item label="状态">
          <el-radio-group v-model="dialog.form.status">
            <el-radio :value="1">启用</el-radio>
            <el-radio :value="0">禁用</el-radio>
          </el-radio-group>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialog.visible = false">取消</el-button>
        <el-button type="primary" :loading="dialog.saving" @click="save">保存</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="pwdDialog.visible" title="密码已重置" width="380px" align-center>
      <p class="pwd-tip">请把下面的新密码告知该管理员，关闭后无法再查看：</p>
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
import { ElMessage } from 'element-plus'
import {
  adminAccounts, adminCreateAccount, adminDeleteAccount,
  adminResetAccountPassword, adminUpdateAccount
} from '@/api'

const rows = ref([])
const total = ref(0)
const page = ref(1)
const size = ref(10)
const keyword = ref('')
const loading = ref(true)
const dialog = reactive({
  visible: false, saving: false, id: null,
  form: { username: '', password: '', nickname: '', role: 'EDITOR', status: 1 }
})
const pwdDialog = reactive({ visible: false, password: '' })

async function load() {
  loading.value = true
  try {
    const d = await adminAccounts({ page: page.value, size: size.value, keyword: keyword.value.trim() || undefined })
    rows.value = d.records || []
    total.value = d.total || 0
  } catch (e) {
    ElMessage.error(e.message)
  } finally {
    loading.value = false
  }
}

function reload() {
  page.value = 1
  load()
}

function openCreate() {
  dialog.id = null
  dialog.form = { username: '', password: '', nickname: '', role: 'EDITOR', status: 1 }
  dialog.visible = true
}

function openEdit(row) {
  dialog.id = row.id
  dialog.form = {
    username: row.username,
    password: '',
    nickname: row.nickname || '',
    role: row.role || 'EDITOR',
    status: row.status
  }
  dialog.visible = true
}

async function save() {
  if (!dialog.form.username.trim()) return ElMessage.warning('请填写登录账号')
  if (!dialog.id && (!dialog.form.password || dialog.form.password.length < 6)) {
    return ElMessage.warning('新增账号必须设置至少 6 位密码')
  }
  dialog.saving = true
  try {
    if (dialog.id) {
      await adminUpdateAccount(dialog.id, { ...dialog.form })
      ElMessage.success('已保存')
    } else {
      await adminCreateAccount({ ...dialog.form })
      ElMessage.success('账号已创建')
    }
    dialog.visible = false
    load()
  } catch (e) {
    ElMessage.error(e.message)
  } finally {
    dialog.saving = false
  }
}

async function resetPwd(row) {
  try {
    const d = await adminResetAccountPassword(row.id)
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
    await adminDeleteAccount(row.id)
    ElMessage.success('已删除')
    load()
  } catch (e) {
    ElMessage.error(e.message)
  }
}

onMounted(load)
</script>

<style scoped>
.toolbar { display: flex; gap: 10px; align-items: center; margin-bottom: 12px; }
.kw { width: 260px; }
.spacer { flex: 1; }
.tip { margin-bottom: 14px; }
.pager { display: flex; justify-content: flex-end; margin-top: 16px; }
.muted { color: #bbb; }
.ops { display: flex; align-items: center; gap: 2px; white-space: nowrap; }
.pwd-tip { font-size: 13px; color: #6d6459; margin: 0 0 10px; }
.pwd-box {
  font-family: Consolas, monospace; font-size: 22px; letter-spacing: 3px;
  text-align: center; padding: 14px; background: #faf5ea;
  border-radius: 8px; color: var(--ly-red);
}
</style>
