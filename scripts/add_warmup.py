p = r"D:\毕业设计\ai-service\app.py"
s = open(p, encoding="utf-8").read()
if "预热" in s:
    print("already")
else:
    old = "if __name__ == '__main__':"
    new = ("if __name__ == '__main__':" + chr(10) +
           "    # 后台线程预热 Whisper，避免第一次语音请求等 20 多秒" + chr(10) +
           "    import threading" + chr(10) +
           "    threading.Thread(target=_get_whisper, daemon=True).start()")
    assert old in s
    s = s.replace(old, new, 1)
    open(p, "w", encoding="utf-8", newline="").write(s)
    print("warmup added")