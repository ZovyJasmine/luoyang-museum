p = r"D:\毕业设计\ai-service\app.py"
s = open(p, encoding="utf-8").read()
old = """        base = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                            '..', 'build', 'models', 'whisper-small'))
        _WHISPER['model'] = WhisperModel(base, device='cpu', compute_type='int8')"""
new = """        # 用 base 模型：转写约 0.7 秒，远快于 small/medium；
        # 准确率一般，但识别结果直接填进输入框，用户可以自己改
        root = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                            '..', 'build', 'models', 'whisper'))
        _WHISPER['model'] = WhisperModel('base', device='cpu', compute_type='int8',
                                         download_root=root)"""
assert old in s
s = s.replace(old, new, 1)
open(p, "w", encoding="utf-8", newline="").write(s)
print("已切回 base 模型")