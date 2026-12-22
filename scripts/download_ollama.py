# -*- coding: utf-8 -*-
import os, time, urllib.request

url = 'https://ollama.com/download/OllamaSetup.exe'
dst = r'D:\毕业设计\build\OllamaSetup.exe'
total = 1771.9 * 1024 * 1024

start = os.path.getsize(dst) if os.path.exists(dst) else 0
headers = {'User-Agent': 'Mozilla/5.0'}
if start:
    headers['Range'] = 'bytes=%d-' % start

req = urllib.request.Request(url, headers=headers)
r = urllib.request.urlopen(req, timeout=60)
mode = 'ab' if start else 'wb'
done = start
t0 = time.time()
last = 0
with open(dst, mode) as f:
    while True:
        chunk = r.read(1024 * 512)
        if not chunk:
            break
        f.write(chunk)
        done += len(chunk)
        pct = done / total * 100
        if pct - last >= 5:
            sp = (done - start) / 1024 / 1024 / max(time.time() - t0, 1)
            print('%.0f%%  %.0f MB  %.2f MB/s' % (pct, done/1024/1024, sp), flush=True)
            last = pct
print('完成 %.1f MB，用时 %.1f 分钟' % (os.path.getsize(dst)/1024/1024, (time.time()-t0)/60))