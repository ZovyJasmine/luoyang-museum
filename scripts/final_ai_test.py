import json, urllib.request
data = open(r'D:\毕业设计\文物照片\60-三彩天王俑.png','rb').read()
b = '----bnd'
body = (b'--'+b.encode()+b'\r\nContent-Disposition: form-data; name="file"; filename="t.png"\r\nContent-Type: image/png\r\n\r\n'
        + data + b'\r\n--'+b.encode()+b'--\r\n')
req = urllib.request.Request('http://localhost:8080/api/recognize', data=body,
        headers={'Content-Type':'multipart/form-data; boundary='+b})
r = json.loads(urllib.request.urlopen(req, timeout=40).read().decode('utf-8'))
print('识别接口 code=%s' % r['code'])
for i,x in enumerate(r['data'][:3],1):
    print('  %d. %-18s %.4f' % (i, x['name'], x['score']))