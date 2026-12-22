p = r"D:\毕业设计\frontend\src\views\HomeView.vue"
s = open(p, encoding="utf-8").read()
NL = chr(10)

# 模板：馆藏精选前插入猜你喜欢
if "猜你喜欢" not in s:
    section = """    <!-- 猜你喜欢（登录后按行为推荐） -->
    <section v-if="userStore.token && recommend.length" class="container block">
      <div class="block-head">
        <div>
          <h2 class="section-title">猜你喜欢</h2>
          <div class="section-sub">根据你的浏览、收藏与提问推荐</div>
        </div>
      </div>
      <div class="grid">
        <RelicCard v-for="r in recommend" :key="r.id" :relic="r" />
      </div>
    </section>

"""
    marker = '    <!-- 精选文物 -->'
    assert marker in s
    s = s.replace(marker, section + marker, 1)

# script
s = s.replace("import { onMounted, reactive, ref } from 'vue'",
              "import { onMounted, reactive, ref, watch } from 'vue'", 1)
s = s.replace("import { getFeatured, getDaily, getCategories, getSites } from '@/api'",
              "import { getFeatured, getDaily, getCategories, getSites, getUserRecommend } from '@/api'" + NL +
              "import { userStore } from '@/stores/user'", 1)
if "const recommend = ref" not in s:
    s = s.replace("const featured = ref([])",
                  "const recommend = ref([])" + NL + "const featured = ref([])", 1)
    s = s.replace("onMounted(async () => {",
                  """async function loadRecommend() {
  if (!userStore.token) {
    recommend.value = []
    return
  }
  try {
    recommend.value = (await getUserRecommend(6)) || []
  } catch (e) {
    recommend.value = []
  }
}

watch(() => userStore.token, loadRecommend)

onMounted(async () => {
  loadRecommend()""", 1)
    open(p, "w", encoding="utf-8", newline="").write(s)
    print("首页已加猜你喜欢")