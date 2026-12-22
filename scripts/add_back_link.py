p = r"D:\毕业设计\frontend\src\views\admin\AdminLayout.vue"
s = open(p, encoding="utf-8").read()

old = """        <div class="right">
          <span class="user"><el-icon><User /></el-icon> {{ name }}</span>"""
new = """        <div class="right">
          <router-link to="/" class="to-front">
            <el-icon><Back /></el-icon> 返回前台
          </router-link>
          <span class="user"><el-icon><User /></el-icon> {{ name }}</span>"""
assert old in s
s = s.replace(old, new, 1)

old_css = """.user { font-size: 13px; color: var(--ly-muted); display: flex; align-items: center; gap: 4px; }"""
new_css = """.to-front {
  display: inline-flex; align-items: center; gap: 4px;
  font-size: 13px; color: #8a8378; padding: 5px 10px;
  border-radius: 6px; transition: .18s;
}
.to-front:hover { color: var(--ly-red); background: #f7f1e6; }

.user { font-size: 13px; color: var(--ly-muted); display: flex; align-items: center; gap: 4px; }"""
assert old_css in s
s = s.replace(old_css, new_css, 1)

open(p, "w", encoding="utf-8", newline="").write(s)
print("顶栏已加「返回前台」")