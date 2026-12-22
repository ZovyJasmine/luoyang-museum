# -*- coding: utf-8 -*-
import json, subprocess

mysql = r'C:\Program Files\MySQL\MySQL Server 8.1\bin\mysql.exe'
def run(q):
    return subprocess.run([mysql,'-uroot','-p123456','-D','luoyang_museum','-N','-B',
                           '--default-character-set=utf8mb4','-e',q],
                          capture_output=True, encoding='utf-8').stdout

names = {}
for line in run("SELECT id,name FROM relic_category;").strip().splitlines():
    p = line.split('\t')
    if len(p) >= 2: names[int(p[0])] = p[1]

rows = []
for line in run("SELECT id,name,dynasty_id,category_id,audio_url,summary FROM relic ORDER BY id;").strip().splitlines():
    p = line.split('\t')
    if len(p) < 6: continue
    rows.append({'id':int(p[0]),'name':p[1],'dynasty':names.get(int(p[2]),''),
                 'category':names.get(int(p[3]),''),'audio':p[4],'summary':p[5]})

html = r'''<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">
<title>语音讲解预览</title>
<style>
body{margin:0;background:#f6f1e7;font-family:"Microsoft YaHei",sans-serif;color:#2f2f2f}
.wrap{max-width:900px;margin:0 auto;padding:24px 18px 60px}
h1{font-size:20px;color:#7a1c1c;margin:0 0 4px}
.sub{font-size:13px;color:#8a8378;margin-bottom:16px}
input{width:100%;box-sizing:border-box;padding:10px 12px;border:1px solid #d8d0c2;border-radius:8px;font-size:14px;outline:none;background:#fffdf8;margin-bottom:14px}
input:focus{border-color:#a83232}
.item{background:#fff;border-radius:10px;padding:14px 16px;margin-bottom:12px;box-shadow:0 1px 4px rgba(0,0,0,.06)}
.item .t{display:flex;align-items:baseline;gap:8px;flex-wrap:wrap}
.item b{font-size:15px}
.item .tag{font-size:12px;color:#8a8378}
.item p{font-size:13px;color:#777;line-height:1.6;margin:6px 0 10px}
audio{width:100%;height:34px}
</style></head><body><div class="wrap">
<h1>洛阳博物馆 · 语音讲解预览</h1>
<div class="sub">共 __N__ 条，女声（晓晓），语速 -5%</div>
<input id="q" placeholder="搜索文物名称">
<div id="list"></div>
</div>
<script>
const D = __DATA__;
const base = 'http://localhost:8080';
const list = document.getElementById('list');
function render(arr){
  list.innerHTML = arr.map(x=>`
    <div class="item">
      <div class="t"><b>${x.id}. ${x.name}</b><span class="tag">${x.dynasty} · ${x.category}</span></div>
      <p>${x.summary||''}</p>
      <audio controls preload="none" src="${base}${x.audio}"></audio>
    </div>`).join('');
}
render(D);
document.getElementById('q').addEventListener('input', e=>{
  const v = e.target.value.trim();
  render(!v ? D : D.filter(x=>x.name.includes(v)||x.dynasty.includes(v)||x.category.includes(v)));
});
</script></body></html>'''

html = html.replace('__N__', str(len(rows))).replace('__DATA__', json.dumps(rows, ensure_ascii=False))
open(r'D:\毕业设计\build\mapdemo\voice.html','w',encoding='utf-8').write(html)
print('语音预览页已生成，共', len(rows), '条')