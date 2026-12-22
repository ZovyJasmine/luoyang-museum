<template>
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
