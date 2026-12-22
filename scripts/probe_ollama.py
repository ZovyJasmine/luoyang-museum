# -*- coding: utf-8 -*-
import urllib.request
url = 'https://ollama.com/download/OllamaSetup.exe'
req = urllib.request.Request(url, method='HEAD', headers={'User-Agent':'Mozilla/5.0'})
try:
    r = urllib.request.urlopen(req, timeout=20)
    size = r.headers.get('Content-Length')
    print('状态', r.status, '大小', round(int(size)/1024/1024,1) if size else '?', 'MB')
    print('最终地址', r.geturl())
except Exception as e:
    print('HEAD 失败:', e)