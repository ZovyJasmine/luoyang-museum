import json, time, urllib.request
data = open(r"D:\毕业设计\build\asr_1.mp3", "rb").read()
b = "----bnd"
head = ('--' + b + '\r\nContent-Disposition: form-data; name="file"; filename="a.webm"\r\nContent-Type: audio/webm\r\n\r\n').encode()
tail = ('\r\n--' + b + '--\r\n').encode()
req = urllib.request.Request("http://localhost:8080/api/asr", data=head + data + tail,
                             headers={"Content-Type": "multipart/form-data; boundary=" + b})
t0 = time.time()
r = json.loads(urllib.request.urlopen(req, timeout=180).read().decode())
print("ASR code=%s %.1fs text=%s" % (r["code"], time.time()-t0, r["data"]["text"]))

import urllib.parse
text = urllib.parse.quote(r["data"]["text"])
s = json.loads(urllib.request.urlopen("http://localhost:8080/api/relics/name-suggest?text=" + text, timeout=20).read().decode())
print("候选:", [(x["name"], x["score"]) for x in s["data"]])