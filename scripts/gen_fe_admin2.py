# -*- coding: utf-8 -*-
import os
R = r'D:\毕业设计\frontend'
def w(rel, s):
    p = os.path.join(R, rel); os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, 'w', encoding='utf-8', newline='').write(s); print('写入', rel)

w('src/views/admin/AdminRelicList.vue', '''<template>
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
''')

w('src/views/admin/AdminRelicEdit.vue', '''<template>
  <div v-loading="loading" class="page">
    <el-form ref="formRef" :model="form" :rules="rules" label-width="100px" class="form card">
      <el-row :gutter="18">
        <el-col :span="12">
          <el-form-item label="文物名称" prop="name"><el-input v-model="form.name" /></el-form-item>
        </el-col>
        <el-col :span="12">
          <el-form-item label="文物编号" prop="relicNo"><el-input v-model="form.relicNo" /></el-form-item>
        </el-col>
        <el-col :span="12">
          <el-form-item label="朝代" prop="dynastyId">
            <el-select v-model="form.dynastyId" placeholder="请选择" style="width: 100%">
              <el-option v-for="d in dynasties" :key="d.id" :label="d.name" :value="d.id" />
            </el-select>
          </el-form-item>
        </el-col>
        <el-col :span="12">
          <el-form-item label="分类" prop="categoryId">
            <el-select v-model="form.categoryId" placeholder="请选择" style="width: 100%">
              <el-option v-for="c in categories" :key="c.id" :label="c.name" :value="c.id" />
            </el-select>
          </el-form-item>
        </el-col>
        <el-col :span="12">
          <el-form-item label="尺寸"><el-input v-model="form.sizeText" placeholder="如：高36厘米" /></el-form-item>
        </el-col>
        <el-col :span="12">
          <el-form-item label="重量"><el-input v-model="form.weightText" placeholder="选填，如：约11.3千克" /></el-form-item>
        </el-col>
        <el-col :span="12">
          <el-form-item label="出土地"><el-input v-model="form.provenance" /></el-form-item>
        </el-col>
        <el-col :span="12">
          <el-form-item label="出土年份"><el-input v-model="form.unearthedYear" placeholder="如：1977年" /></el-form-item>
        </el-col>
        <el-col :span="12">
          <el-form-item label="文物级别">
            <el-select v-model="form.level" placeholder="未定级" clearable style="width: 100%">
              <el-option label="一级" :value="1" />
              <el-option label="二级" :value="2" />
              <el-option label="三级" :value="3" />
            </el-select>
          </el-form-item>
        </el-col>
        <el-col :span="12">
          <el-form-item label="排序号"><el-input-number v-model="form.sortNo" :min="0" :step="10" /></el-form-item>
        </el-col>
        <el-col :span="24">
          <el-form-item label="封面图">
            <div class="cover-row">
              <el-input v-model="form.coverUrl" placeholder="/uploads/xxx.png 或点击右侧上传" />
              <el-upload :show-file-list="false" :before-upload="upload" accept="image/*">
                <el-button>上传图片</el-button>
              </el-upload>
              <img v-if="form.coverUrl" :src="form.coverUrl" class="cover-preview" alt="" />
            </div>
          </el-form-item>
        </el-col>
        <el-col :span="24">
          <el-form-item label="一句话简介"><el-input v-model="form.summary" type="textarea" :rows="2" maxlength="500" show-word-limit /></el-form-item>
        </el-col>
        <el-col :span="24">
          <el-form-item label="详细介绍"><el-input v-model="form.description" type="textarea" :rows="6" /></el-form-item>
        </el-col>
        <el-col :span="12">
          <el-form-item label="状态">
            <el-radio-group v-model="form.status">
              <el-radio :value="1">上架</el-radio>
              <el-radio :value="0">草稿</el-radio>
            </el-radio-group>
          </el-form-item>
        </el-col>
        <el-col :span="12">
          <el-form-item label="首页精选">
            <el-switch v-model="form.isFeatured" :active-value="1" :inactive-value="0" />
          </el-form-item>
        </el-col>
      </el-row>

      <div class="foot">
        <el-button @click="$router.push('/admin/relics')">取消</el-button>
        <el-button type="primary" :loading="saving" @click="save">保存</el-button>
      </div>
    </el-form>
  </div>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import {
  adminCategories, adminCreateRelic, adminRelic, adminRelics, adminUpdateRelic, adminUpload
} from '@/api'

const route = useRoute()
const router = useRouter()
const formRef = ref(null)
const loading = ref(false)
const saving = ref(false)
const dynasties = ref([])
const categories = ref([])

const isEdit = !!route.params.id

const form = reactive({
  name: '', relicNo: '', dynastyId: null, categoryId: null,
  sizeText: '', weightText: '', provenance: '', unearthedYear: '',
  level: null, hall: '', summary: '', description: '', coverUrl: '',
  status: 1, isFeatured: 0, sortNo: 0
})

const rules = {
  name: [{ required: true, message: '请填写文物名称', trigger: 'blur' }],
  relicNo: [{ required: true, message: '请填写文物编号', trigger: 'blur' }],
  dynastyId: [{ required: true, message: '请选择朝代', trigger: 'change' }],
  categoryId: [{ required: true, message: '请选择分类', trigger: 'change' }]
}

async function upload(file) {
  try {
    const res = await adminUpload(file)
    form.coverUrl = res.url || res.path || ''
    ElMessage.success('上传成功')
  } catch (e) {
    ElMessage.error(e.message || '上传失败')
  }
  return false
}

async function save() {
  await formRef.value.validate(async (ok) => {
    if (!ok) return
    saving.value = true
    try {
      const payload = { ...form }
      if (isEdit) await adminUpdateRelic(route.params.id, payload)
      else await adminCreateRelic(payload)
      ElMessage.success('保存成功')
      router.push('/admin/relics')
    } catch (e) {
      ElMessage.error(e.message || '保存失败')
    } finally {
      saving.value = false
    }
  })
}

onMounted(async () => {
  loading.value = true
  try {
    const [d, c] = await Promise.all([adminCategories('dynasty'), adminCategories('category')])
    dynasties.value = d || []
    categories.value = c || []
    if (isEdit) {
      const detail = await adminRelic(route.params.id)
      // 后台列表比详情多 status/isFeatured/sortNo，用列表数据补齐
      let extra = {}
      try {
        const page = await adminRelics({ page: 1, size: 200 })
        extra = (page.records || []).find(x => String(x.id) === String(route.params.id)) || {}
      } catch { /* 忽略，用默认值 */ }
      Object.assign(form, {
        name: detail.name || '',
        relicNo: detail.relicNo || '',
        dynastyId: detail.dynastyId ?? null,
        categoryId: detail.categoryId ?? null,
        sizeText: detail.sizeText || '',
        weightText: detail.weightText || '',
        provenance: detail.provenance || '',
        unearthedYear: detail.unearthedYear || '',
        level: detail.level ?? null,
        hall: detail.hall || '',
        summary: detail.summary || '',
        description: detail.description || '',
        coverUrl: detail.coverUrl || '',
        status: extra.status ?? 1,
        isFeatured: extra.isFeatured ?? 0,
        sortNo: extra.sortNo ?? 0
      })
    }
  } finally {
    loading.value = false
  }
})
</script>

<style scoped>
.form { padding: 24px 24px 8px; }
.cover-row { display: flex; gap: 10px; align-items: center; flex-wrap: wrap; }
.cover-preview { width: 64px; height: 64px; object-fit: contain; background: #f4efe4; border-radius: 6px; }
.foot { display: flex; justify-content: flex-end; gap: 10px; padding: 10px 0 18px; }
</style>
''')

w('src/views/admin/AdminCategory.vue', '''<template>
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
''')