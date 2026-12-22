p = r"D:\毕业设计\ai-service\app.py"
s = open(p, encoding="utf-8").read()
NL = chr(10)

if "/asr" in s:
    print("已存在")
else:
    # import
    s = s.replace("import io" + NL, "import io" + NL + "import tempfile" + NL + "import time as _time" + NL + "from difflib import SequenceMatcher" + NL, 1)

    block = (
"# ==================== 语音识别（本地 Whisper）====================" + NL + NL +
"_WHISPER = {'model': None}" + NL + NL +
"ASR_PROMPT = ('以下是关于洛阳博物馆文物的提问，可能涉及朝代、唐三彩、青铜器、玉器、' " + NL +
"              '佛教造像、石刻、出土地等术语。')" + NL + NL +
"def _get_whisper():" + NL +
"    if _WHISPER['model'] is None:" + NL +
"        from faster_whisper import WhisperModel" + NL +
"        base = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__))," + NL +
"                                            '..', 'build', 'models', 'whisper-small'))" + NL +
"        _WHISPER['model'] = WhisperModel(base, device='cpu', compute_type='int8')" + NL +
"        print('Whisper 模型加载完成', flush=True)" + NL +
"    return _WHISPER['model']" + NL + NL +
"@app.post('/asr')" + NL +
"def asr():" + NL +
"    f = request.files.get('file')" + NL +
"    if f is None:" + NL +
"        return jsonify({'code': 400, 'msg': '没有收到音频', 'data': None}), 400" + NL +
"    tmp = os.path.join(tempfile.gettempdir(), 'asr_%d.webm' % int(_time.time() * 1000))" + NL +
"    f.save(tmp)" + NL +
"    try:" + NL +
"        model = _get_whisper()" + NL +
"        segs, _ = model.transcribe(tmp, language='zh', beam_size=5, vad_filter=True," + NL +
"                                   initial_prompt=ASR_PROMPT)" + NL +
"        text = ''.join(x.text for x in segs).strip()" + NL +
"    except Exception as e:" + NL +
"        return jsonify({'code': 500, 'msg': '语音识别失败：' + str(e)[:60], 'data': None}), 500" + NL +
"    finally:" + NL +
"        try:" + NL +
"            os.remove(tmp)" + NL +
"        except Exception:" + NL +
"            pass" + NL +
"    return jsonify({'code': 200, 'msg': 'success', 'data': {'text': text}})" + NL + NL + NL)
    marker = "@app.post('/agent/chat')"
    assert marker in s
    s = s.replace(marker, block + marker, 1)
    open(p, "w", encoding="utf-8", newline="").write(s)
    print("ASR 接口已加入")