p = r"D:\毕业设计\ai-service\app.py"
s = open(p, encoding="utf-8").read()
old = """if __name__ == '__main__':
    # 后台线程预热 Whisper，避免第一次语音请求等 20 多秒
    import threading
    threading.Thread(target=_get_whisper, daemon=True).start()"""
new = """if __name__ == '__main__':
    # 启动时同步预热 Whisper：启动慢几秒，但第一次语音请求不用等 20 秒
    try:
        print('预热 Whisper 模型...', flush=True)
        _get_whisper()
    except Exception as e:
        print('Whisper 预热失败:', e, flush=True)"""
assert old in s
s = s.replace(old, new, 1)
open(p, "w", encoding="utf-8", newline="").write(s)
print("已改为同步预热")