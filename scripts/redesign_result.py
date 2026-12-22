p = r"D:\毕业设计\frontend\src\views\RecognizeView.vue"
s = open(p, encoding="utf-8").read()

start = s.index('    <div v-if="results.length" class="results">')
end = s.index('  </div>\n</template>')
new_tpl = '''    <div v-if="results.length" class="results">
      <h2 class="section-title">识别结果</h2>
      <div class="section-sub">最相似的一件，以及另外四件相近馆藏，点击可查看详情</div>

      <router-link v-if="results[0]" :to="`/relics/${results[0].id}`" class="best card">
        <div class="best-img">
          <img :src="results[0].coverUrl || '/uploads/placeholder.svg'" :alt="results[0].name" />
        </div>
        <span class="badge">最相似</span>
        <h3>{{ results[0].name }}</h3>
        <span class="more">查看详情 →</span>
      </router-link>

      <div v-if="results.length > 1" class="others">
        <router-link
          v-for="r in results.slice(1, 5)"
          :key="r.id"
          :to="`/relics/${r.id}`"
          class="other card"
        >
          <img :src="r.coverUrl || '/uploads/placeholder.svg'" :alt="r.name" />
          <b>{{ r.name }}</b>
        </router-link>
      </div>
    </div>
'''
s = s[:start] + new_tpl + s[end:]

sstart = s.index('.results { margin-top: 30px; }')
send = s.index('</style>')
new_css = '''.results { margin-top: 30px; }

.best {
  display: flex; flex-direction: column; align-items: center;
  padding: 22px 20px 24px; margin-top: 10px; transition: transform .2s, box-shadow .2s;
}
.best:hover { transform: translateY(-3px); box-shadow: 0 10px 26px rgba(80, 40, 20, .12); }
.best-img {
  width: 100%; display: flex; justify-content: center; align-items: center;
  background: #f7f2e8; border-radius: 10px; padding: 20px;
}
.best-img img { max-height: 340px; max-width: 100%; object-fit: contain; }
.badge {
  margin-top: 16px; font-size: 11px; color: #fff; background: var(--ly-red);
  padding: 2px 12px; border-radius: 10px; letter-spacing: 1px;
}
.best h3 {
  font-family: "Songti SC", "SimSun", serif; font-size: 24px;
  margin: 10px 0 6px; letter-spacing: 2px; color: #3a2a22;
}
.more { font-size: 13px; color: var(--ly-red); }

.others {
  display: grid; grid-template-columns: repeat(4, 1fr); gap: 14px; margin-top: 16px;
}
.other {
  padding: 12px 12px 14px; display: flex; flex-direction: column;
  align-items: center; gap: 8px; transition: transform .18s, box-shadow .18s;
}
.other:hover { transform: translateY(-3px); box-shadow: 0 8px 20px rgba(80, 40, 20, .1); }
.other img {
  width: 100%; height: 120px; object-fit: contain;
  background: #f7f2e8; border-radius: 8px;
}
.other b { font-size: 13px; text-align: center; color: #3a3a3a; font-weight: 600; }

@media (max-width: 768px) {
  .others { grid-template-columns: repeat(2, 1fr); }
  .best-img img { max-height: 240px; }
}
'''
s = s[:sstart] + new_css + s[send:]
open(p, "w", encoding="utf-8", newline="").write(s)
print("识别结果区已改版")