# -*- coding: utf-8 -*-
import time, urllib.request
url = 'https://ollama.com/download/OllamaSetup.exe'
req = urllib.request.Request(url, headers={'User-Agent':'Mozilla/5.0'})
r = urllib.request.urlopen(req, timeout=30)
t0 = time.time(); got = 0
while time.time() - t0 < 10:
    chunk = r.read(1024 * 256)
    if not chunk: break
    got += len(chunk)
dt = time.time() - t0
print('10 秒下载 %.1f MB，速度 %.2f MB/s' % (got/1024/1024, got/1024/1024/dt))
print('预估总耗时 %.0f 分钟' % (1771.9/(got/1024/1024/dt)/60))
r.close()