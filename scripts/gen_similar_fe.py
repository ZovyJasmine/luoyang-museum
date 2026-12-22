R = r"D:\毕业设计\frontend\src"
NL = chr(10)

# api 加 getSimilar
p = R + r"\api\index.js"
s = open(p, encoding="utf-8").read()
if "getSimilar" not in s:
    s = s.replace("export const getRelated = (id) => http.get(`/relics/${id}/related`)",
                  "export const getRelated = (id) => http.get(`/relics/${id}/related`)" + NL +
                  "export const getSimilar = (id) => http.get(`/relics/${id}/similar`)", 1)
    open(p, "w", encoding="utf-8", newline="").write(s)
    print("api 已加 getSimilar")

# 详情页改用相似推荐
p = R + r"\views\RelicDetailView.vue"
s = open(p, encoding="utf-8").read()
s = s.replace("import { addFavorite, getRelic, getRelated, isFavorite, removeFavorite } from '@/api'",
              "import { addFavorite, getRelic, getSimilar, isFavorite, removeFavorite } from '@/api'", 1)
s = s.replace("related.value = (await getRelated(id).catch(() => [])) || []",
              "related.value = (await getSimilar(id).catch(() => [])) || []", 1)
s = s.replace('<h2 class="section-title">相关文物</h2>', '<h2 class="section-title">相似文物</h2>', 1)
open(p, "w", encoding="utf-8", newline="").write(s)
print("详情页已改用相似推荐")