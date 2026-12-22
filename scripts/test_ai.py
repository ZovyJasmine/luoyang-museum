# -*- coding: utf-8 -*-
import json, urllib.request
# 手工构造 multipart，避免依赖 requests
p = r'D:\毕业设计\文物照片\59-三彩骆驼.png'
data = open(p,'rb').read()
boundary = '----testboundary123'
body = (b'--' + boundary.encode() + b'\r\n'
        b'Content-Disposition: form-data; name="file"; filename="test.png"\r\n'
        b'Content-Type: image/png\r\n\r\n' + data + b'\r\n'
        b'--' + boundary.encode() + b'--\r\n')
req = urllib.request.Request('http://127.0.0.1:8081/recognize', data=body,
        headers={'Content-Type':'multipart/form-data; boundary='+boundary})
r = json.loads(urllib.request.urlopen(req, timeout=30).read().decode('utf-8'))
print('code=%s msg=%s' % (r['code'], r['msg']))
for i,x in enumerate(r['data'],1):
    print('  %d. %-22s %.4f' % (i, x['name'], x['score']))