R = r"D:\毕业设计\frontend\src"
NL = chr(10)

# 1) 详情页浏览埋点
p = R + r"\views\RelicDetailView.vue"
s = open(p, encoding="utf-8").read()
s = s.replace("import { addFavorite, getRelic, getSimilar, isFavorite, removeFavorite } from '@/api'",
              "import { addFavorite, getRelic, getSimilar, isFavorite, removeFavorite, userBehavior } from '@/api'", 1)
if "userBehavior({" not in s:
    s = s.replace("    loadFav()",
                  "    loadFav()" + NL +
                  "    // 登录用户记录浏览行为，用于偏好分析" + NL +
                  "    if (userStore.token) {" + NL +
                  "      userBehavior({ type: 'view', relicId: Number(id) }).catch(() => {})" + NL +
                  "    }", 1)
    open(p, "w", encoding="utf-8", newline="").write(s)
    print("详情页已加浏览埋点")

# 2) 列表筛选埋点
p = R + r"\views\RelicListView.vue"
s = open(p, encoding="utf-8").read()
s = s.replace("import { getCategories, getRelics } from '@/api'",
              "import { getCategories, getRelics, userBehavior } from '@/api'" + NL +
              "import { userStore } from '@/stores/user'", 1)
if "userBehavior({" not in s:
    old = """function reload() {
  query.page = 1
  load()
}"""
    new = """function reload() {
  query.page = 1
  // 只在筛选条件变化时记录，翻页不重复记
  if (userStore.token && (query.keyword || query.dynastyId || query.categoryId)) {
    userBehavior({
      type: 'search',
      keyword: query.keyword || null,
      dynastyId: query.dynastyId || null,
      categoryId: query.categoryId || null
    }).catch(() => {})
  }
  load()
}"""
    assert old in s
    s = s.replace(old, new, 1)
    open(p, "w", encoding="utf-8", newline="").write(s)
    print("列表页已加筛选埋点")