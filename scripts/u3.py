p = r"D:\毕业设计\frontend\src\views\admin\AdminUserList.vue"
part = """
<script setup>
import { onMounted, reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { adminDeleteUser, adminResetUserPassword, adminUserStatus, adminUsers } from '@/api'

const rows = ref([])
const total = ref(0)
const loading = ref(true)
const query = reactive({ page: 1, size: 10, keyword: '' })
const pwdDialog = reactive({ visible: false, password: '' })

async function load() {
  loading.value = true
  try {
    const d = await adminUsers({
      page: query.page, size: query.size,
      keyword: query.keyword.trim() || undefined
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
  const next = row.status === 1 ? 0 : 1
  try {
    await adminUserStatus(row.id, next)
    ElMessage.success(next === 1 ? '已启用' : '已禁用，该用户登录态同时失效')
    load()
  } catch (e) { ElMessage.error(e.message) }
}

async function resetPwd(row) {
  try {
    const d = await adminResetUserPassword(row.id)
    pwdDialog.password = d.password
    pwdDialog.visible = true
  } catch (e) { ElMessage.error(e.message) }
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
  } catch (e) { ElMessage.error(e.message) }
}

onMounted(load)
</script>

<style scoped>
.toolbar { display: flex; gap: 10px; align-items: center; margin-bottom: 14px; }
.kw { width: 280px; }
.spacer { flex: 1; }
.hint { font-size: 13px; color: var(--ly-muted); }
.pager { display: flex; justify-content: flex-end; margin-top: 16px; }
.muted { color: #bbb; }
.pwd-tip { font-size: 13px; color: #6d6459; margin: 0 0 10px; }
.pwd-box {
  font-family: Consolas, monospace; font-size: 22px; letter-spacing: 3px;
  text-align: center; padding: 14px; background: #faf5ea;
  border-radius: 8px; color: var(--ly-red);
}
</style>
"""
open(p, "a", encoding="utf-8", newline="").write(part)
print("script/style added")