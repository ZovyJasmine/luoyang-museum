import json, urllib.request
p = r'D:\毕业设计\文物照片\45-三彩蓝釉白斑马.png'
data = open(p,'rb').read()
b = '----bnd'
body = (b'--'+b.encode()+b'\r\nContent-Disposition: form-data; name="file"; filename="t.png"\r\nContent-Type: image/png\r\n\r\n'
        + data + b'\r\n--'+b.encode()+b'--\r\n')
req = urllib.request.Request('http://localhost:8080/api/recognize', data=body,
        headers={'Content-Type':'multipart/form-data; boundary='+b})
r = json.loads(urllib.request.urlopen(req, timeout=40).read().decode('utf-8'))
print('code=%s msg=%s' % (r['code'], r['msg']))
for i,x in enumerate(r['data'],1): print('  %d. %-20s %.4f' % (i, x['name'], x['score']))