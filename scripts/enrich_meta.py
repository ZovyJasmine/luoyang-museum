# -*- coding: utf-8 -*-
import json, subprocess
OUT = r'D:\毕业设计\build\models\clip-vit-base-patch32'
mysql = r'C:\Program Files\MySQL\MySQL Server 8.1\bin\mysql.exe'
raw = subprocess.run([mysql,'-uroot','-p123456','-D','luoyang_museum','-N','-B',
                      '--default-character-set=utf8mb4',
                      '-e','SELECT id,name,cover_url FROM relic ORDER BY id;'],
                     capture_output=True, encoding='utf-8').stdout
info = {}
for line in raw.strip().splitlines():
    p = line.split('\t')
    if len(p) >= 3:
        info[int(p[0])] = {'name': p[1], 'cover': p[2]}
meta = json.load(open(OUT + r'\features_meta.json', encoding='utf-8'))
items = []
for i in meta['ids']:
    d = info.get(i, {'name': '未知', 'cover': ''})
    items.append({'id': i, 'name': d['name'], 'cover': d['cover']})
meta['items'] = items
json.dump(meta, open(OUT + r'\features_meta.json','w',encoding='utf-8'), ensure_ascii=False, indent=1)
print('meta 已补名称，共', len(items), '条')
print('示例:', items[0])