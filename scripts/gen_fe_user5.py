p = r"D:\毕业设计\frontend\src\views\RelicDetailView.vue"
s = open(p, encoding="utf-8").read()

# 1) 收藏按钮
old_btn = """            <el-button @click="goRecognize">
              <el-icon><Camera /></el-icon> 拍照识别
            </el-button>
          </div>"""
new_btn = """            <el-button @click="goRecognize">
              <el-icon><Camera /></el-icon> 拍照识别
            </el-button>
            <el-button :type="fav ? 'warning' : 'default'" :loading="favBusy" @click="toggleFav">
              <el-icon><Star /></el-icon> {{ fav ? '已收藏' : '收藏' }}
            </el-button>
          </div>"""
assert old_btn in s
s = s.replace(old_btn, new_btn, 1)

# 2) 登录弹窗
old_end = """    <el-empty v-else-if="!loading" description="文物不存在或已下架" />
  </div>"""
new_end = """    <el-empty v-else-if="!loading" description="文物不存在或已下架" />

    <UserAuthDialog v-model="authVisible" @success="loadFav" />
  </div>"""
assert old_end in s
s = s.replace(old_end, new_end, 1)

# 3) imports
s = s.replace("import { getRelic, getRelated } from '@/api'",
              "import UserAuthDialog from '@/components/UserAuthDialog.vue'\nimport { addFavorite, getRelic, getRelated, isFavorite, removeFavorite } from '@/api'\nimport { userStore } from '@/stores/user'", 1)

# 4) 状态
s = s.replace("const audioDuration = ref('—')",
              "const audioDuration = ref('—')\nconst fav = ref(false)\nconst favBusy = ref(false)\nconst authVisible = ref(false)", 1)

# 5) load 后查收藏状态
s = s.replace("""    relic.value = await getRelic(id)
    related.value = (await getRelated(id).catch(() => [])) || []""",
              """    relic.value = await getRelic(id)
    related.value = (await getRelated(id).catch(() => [])) || []
    loadFav()""", 1)

# 6) 方法
s = s.replace("function goMap() {", """async function loadFav() {
  if (!userStore.token || !relic.value) {
    fav.value = false
    return
  }
  try {
    fav.value = await isFavorite(relic.value.id)
  } catch {
    fav.value = false
  }
}

async function toggleFav() {
  if (!relic.value) return
  if (!userStore.token) {
    authVisible.value = true
    return
  }
  favBusy.value = true
  try {
    if (fav.value) {
      await removeFavorite(relic.value.id)
      fav.value = false
      ElMessage.success('已取消收藏')
    } else {
      await addFavorite(relic.value.id)
      fav.value = true
      ElMessage.success('收藏成功')
    }
  } catch (e) {
    ElMessage.error(e.message || '操作失败')
  } finally {
    favBusy.value = false
  }
}

function goMap() {""", 1)

open(p, "w", encoding="utf-8", newline="").write(s)
print("详情页已加收藏按钮")