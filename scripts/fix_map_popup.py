# -*- coding: utf-8 -*-
p = r'D:\毕业设计\frontend\src\views\MapView.vue'
s = open(p, encoding='utf-8').read()

old = """  const items = (s.items || []).map(i => `
    <div class="iw-item">
      <a href="/relics/${i.id}" target="_blank" rel="noopener">
        <b>${i.name}</b><span>${i.dynastyName || ''} · ${i.categoryName || ''}</span>
      </a>
      <p>${i.summary || ''}</p>
    </div>`).join('')"""
new = """  const items = (s.items || []).map(i => `
    <div class="iw-item">
      <a href="/relics/${i.id}" target="_blank" rel="noopener">
        ${i.coverUrl ? `<img class="iw-cover" src="${i.coverUrl}" alt="">` : ''}
        <div class="iw-txt">
          <b>${i.name}</b><span>${i.dynastyName || ''} · ${i.categoryName || ''}</span>
          <p>${i.summary || ''}</p>
        </div>
      </a>
    </div>`).join('')"""
assert old in s
s = s.replace(old, new)

# 删掉原来没生效的 :deep 样式，改用全局样式
start = s.find(':deep(.iw) {')
end = s.find('@media (max-width: 768px)')
assert start > 0 and end > start
s = s[:start] + s[end:]

# 追加一个不带 scoped 的样式块，高德气泡挂在 body 下，只能用全局样式
s = s.rstrip() + """

<style>
/* 高德 InfoWindow 的内容会被插到 body 下，组件 scoped 样式管不到，必须写成全局 */
.iw { width: 320px; max-height: 360px; overflow: auto; font-family: "Microsoft YaHei", sans-serif; }
.iw h3 { margin: 0 0 4px; font-size: 15px; color: #7a1c1c; letter-spacing: 1px; }
.iw-meta { font-size: 12px; color: #8a8378; margin-bottom: 8px; padding-bottom: 8px; border-bottom: 1px dashed #e6ddcd; }
.iw-item { padding: 9px 0; border-top: 1px solid #f0ebe0; }
.iw-item:first-of-type { border-top: none; }
.iw-item a { display: flex; gap: 10px; text-decoration: none; color: inherit; }
.iw-item a:hover b { color: #a83232; }
.iw-cover { width: 52px; height: 52px; flex: none; object-fit: contain; background: #f4efe4; border-radius: 6px; }
.iw-txt { min-width: 0; flex: 1; }
.iw-txt b { font-size: 13.5px; color: #2f2f2f; transition: color .15s; }
.iw-txt span { font-size: 11.5px; color: #a08d6e; margin-left: 6px; background: #f8f2e6; padding: 1px 7px; border-radius: 9px; }
.iw-txt p { margin: 4px 0 0; font-size: 12px; line-height: 1.55; color: #7b7469; display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; }
.amap-info-content { border-radius: 8px; padding: 12px 14px; }
</style>
"""
open(p, 'w', encoding='utf-8', newline='').write(s)
print('MapView 弹窗已加缩略图 + 全局样式')