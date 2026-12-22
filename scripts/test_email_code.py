import json, time, urllib.request, urllib.error
def post(url, body):
    req = urllib.request.Request(url, data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    try:
        return json.loads(urllib.request.urlopen(req, timeout=60).read().decode())
    except urllib.error.HTTPError as e:
        return json.loads(e.read().decode())

t0 = time.time()
r = post("http://localhost:8080/api/user/forgot/send-code", {"username": "testuser"})
print("发送验证码: code=%s msg=%s data=%s 耗时 %.1fs" % (r["code"], r["msg"], r.get("data"), time.time()-t0))

r2 = post("http://localhost:8080/api/user/forgot/send-code", {"username": "testuser"})
print("60 秒内再发: code=%s msg=%s" % (r2["code"], r2["msg"]))

r3 = post("http://localhost:8080/api/user/forgot/send-code", {"username": "nobody999"})
print("不存在的用户: code=%s msg=%s" % (r3["code"], r3["msg"]))