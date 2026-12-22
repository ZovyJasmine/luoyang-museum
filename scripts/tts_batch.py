# -*- coding: utf-8 -*-
import asyncio, os, subprocess, time, edge_tts

mysql = r'C:\Program Files\MySQL\MySQL Server 8.1\bin\mysql.exe'
OUT = r'D:\毕业设计\backend\uploads\audio'
os.makedirs(OUT, exist_ok=True)

def run(q):
    return subprocess.run([mysql,'-uroot','-p123456','-D','luoyang_museum','-N','-B',
                           '--default-character-set=utf8mb4','-e',q],
                          capture_output=True, encoding='utf-8').stdout

names = {}
for line in run("SELECT id,name FROM relic_category WHERE type='dynasty';").strip().splitlines():
    p = line.split('\t')
    if len(p) >= 2: names[int(p[0])] = p[1]

rows = []
for line in run("SELECT id,name,dynasty_id,description FROM relic ORDER BY id;").strip().splitlines():
    p = line.split('\t')
    if len(p) < 4: continue
    rows.append((int(p[0]), p[1], names.get(int(p[2]),''), p[3]))

print('待处理', len(rows), '条')
ok = skip = fail = 0
for rid, name, dyn, desc in rows:
    path = os.path.join(OUT, '%d.mp3' % rid)
    if os.path.exists(path) and os.path.getsize(path) > 10000:
        skip += 1; continue
    text = ('《%s》，%s。%s' % (name, dyn, desc)).replace('\n', ' ')
    try:
        async def gen():
            c = edge_tts.Communicate(text, 'zh-CN-XiaoxiaoNeural', rate='-5%')
            await c.save(path)
        asyncio.run(gen())
        ok += 1
        print('%2d %-22s %dKB' % (rid, name[:20], os.path.getsize(path)//1024), flush=True)
    except Exception as e:
        fail += 1
        print('%2d %-22s FAIL %s' % (rid, name[:20], str(e)[:50]), flush=True)
    time.sleep(0.4)

print('\n完成：新生成 %d，跳过 %d，失败 %d' % (ok, skip, fail))