<template>
  <div class="page">
    <el-row :gutter="18">
      <el-col :span="12">
        <div class="card panel">
          <div class="head">
            <b>朝代分类</b>
            <el-button type="primary" size="small" @click="openDialog('dynasty')">新增朝代</el-button>
          </div>
          <el-table :data="dynasties" v-loading="loading" stripe>
            <el-table-column prop="name" label="名称" />
            <el-table-column prop="sortNo" label="排序" width="90" />
            <el-table-column label="操作" width="130">
              <template #default="{ row }">
                <el-button link type="primary" @click="openDialog('dynasty', row)">编辑</el-button>
                <el-popconfirm title="确定删除？" @confirm="remove(row)">
                  <template #reference><el-button link type="danger">删除</el-button></template>
                </el-popconfirm>
              </template>
            </el-table-column>
          </el-table>
        </div>
      </el-col>
      <el-col :span="12">
        <div class="card panel">
          <div class="head">
            <b>文物分类</b>
            <el-button type="primary" size="small" @click="openDialog('category')">新增分类</el-button>
          </div>
          <el-table :data="categories" v-loading="loading" stripe>
            <el-table-column prop="name" label="名称" />
            <el-table-column prop="sortNo" label="排序" width="90" />
            <el-table-column label="操作" width="130">
              <template #default="{ row }">
                <el-button link type="primary" @click="openDialog('category', row)">编辑</el-button>
                <el-popconfirm title="确定删除？" @confirm="remove(row)">
                  <template #reference><el-button link type="danger">删除</el-button></template>
                </el-popconfirm>
              </template>
            </el-table-column>
          </el-table>
        </div>
      </el-col>
    </el-row>

    <el-dialog v-model="dlg.visible" :title="dlg.id ? '编辑分类' : '新增分类'" width="420px">
      <el-form label-width="80px">
        <el-form-item label="类型">
          <el-tag>{{ dlg.type === 'dynasty' ? '朝代' : '文物分类' }}</el-tag>
        </el-form-item>
        <el-form-item label="名称"><el-input v-model="dlg.name" /></el-form-item>
        <el-form-item label="排序号"><el-input-number v-model="dlg.sortNo" :min="0" :step="10" /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dlg.visible = false">取消</el-button>
        <el-button type="primary" :loading="dlg.saving" @click="submit">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'
import {
  adminCategories, adminCreateCategory, adminDeleteCategory, adminUpdateCategory
} from '@/api'

const dynasties = ref([])
const categories = ref([])
const loading = ref(true)

const dlg = reactive({ visible: false, id: null, type: 'dynasty', name: '', sortNo: 0, saving: false })

async function load() {
  loading.value = true
  try {
    const [d, c] = await Promise.all([adminCategories('dynasty'), adminCategories('category')])
    dynasties.value = d || []
    categories.value = c || []
  } finally {
    loading.value = false
  }
}

function openDialog(type, row = null) {
  Object.assign(dlg, {
    visible: true, type, id: row?.id || null,
    name: row?.name || '', sortNo: row?.sortNo ?? 0, saving: false
  })
}

async function submit() {
  if (!dlg.name.trim()) return ElMessage.warning('请填写名称')
  dlg.saving = true
  try {
    const payload = { type: dlg.type, name: dlg.name.trim(), sortNo: dlg.sortNo }
    if (dlg.id) await adminUpdateCategory(dlg.id, payload)
    else await adminCreateCategory(payload)
    ElMessage.success('已保存')
    dlg.visible = false
    load()
  } catch (e) {
    ElMessage.error(e.message)
  } finally {
    dlg.saving = false
  }
}

async function remove(row) {
  try {
    await adminDeleteCategory(row.id)
    ElMessage.success('已删除')
    load()
  } catch (e) {
    ElMessage.error(e.message || '该分类下还有文物，不能删除')
  }
}

onMounted(load)
</script>

<style scoped>
.panel { padding: 16px 18px; }
.head { display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px; }
.head b { font-size: 15px; color: var(--ly-red); letter-spacing: 1px; }
</style>
