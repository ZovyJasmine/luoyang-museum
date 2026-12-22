import json, time, urllib.request
data = open(r"D:\毕业设计\build\asr_1.mp3", "rb").read()
b = "----bnd"
head = ('--' + b + '\r\nContent-Disposition: form-data; name="file"; filename="a.webm"\r\nContent-Type: audio/webm\r\n\r\n').encode()
tail = ('\r\n--' + b + '--\r\n').encode()
req = urllib.request.Request("http://127.0.0.1:8081/asr", data=head + data + tail,
                             headers={"Content-Type": "multipart/form-data; boundary=" + b})
t0 = time.time()
r = json.loads(urllib.request.urlopen(req, timeout=120).read().decode())
print("code=%s %.1fs" % (r["code"], time.time()-t0))
print("text:", r["data"]["text"])