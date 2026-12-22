import json, urllib.request
def recognize(fname):
    data = open(r"D:\毕业设计\文物照片\%s" % fname, "rb").read()
    b = "----bnd"
    head = ('--' + b + '\r\nContent-Disposition: form-data; name="file"; filename="t.png"\r\nContent-Type: image/png\r\n\r\n').encode()
    tail = ('\r\n--' + b + '--\r\n').encode()
    req = urllib.request.Request("http://localhost:8080/api/recognize", data=head + data + tail,
                                 headers={"Content-Type": "multipart/form-data; boundary=" + b})
    r = json.loads(urllib.request.urlopen(req, timeout=60).read().decode())
    print("【%s】code=%s" % (fname, r["code"]))
    for x in r["data"]:
        print("    %-22s %.3f" % (x["name"], x["score"]))

recognize("45-三彩蓝釉白斑马.png")
recognize("60-三彩天王俑.png")