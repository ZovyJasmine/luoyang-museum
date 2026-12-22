p = r"D:\毕业设计\ai-service\app.py"
s = open(p, encoding="utf-8").read()
NL = chr(10)

if "/suggest" in s:
    print("已存在")
else:
    block = (
"# ==================== 识别结果候选词（拼音匹配）====================" + NL + NL +
"_VOCAB = {'ready': False, 'words': []}" + NL + NL +
"def _py(s):" + NL +
"    from pypinyin import lazy_pinyin" + NL +
"    return ''.join(lazy_pinyin(s or ''))" + NL + NL +
"def _vocab_words():" + NL +
"    if _VOCAB['ready']:" + NL +
"        return _VOCAB['words']" + NL +
"    words = [m['name'] for m in _RAG.get('meta') or []]" + NL +
"    try:" + NL +
"        for t in ('dynasty', 'category'):" + NL +
"            d = _http_json(BACKEND + '/api/categories?type=' + t)" + NL +
"            words += [x['name'] for x in (d.get('data') or [])]" + NL +
"        sites = _http_json(BACKEND + '/api/sites')" + NL +
"        words += [x['name'] for x in (sites.get('data') or [])]" + NL +
"    except Exception:" + NL +
"        pass" + NL +
"    _VOCAB.update({'ready': True, 'words': words})" + NL +
"    return words" + NL + NL +
"@app.get('/suggest')" + NL +
"def suggest():" + NL +
"    text = (request.args.get('text') or '').strip()" + NL +
"    if not text:" + NL +
"        return jsonify({'code': 200, 'msg': 'success', 'data': []})" + NL +
"    results = []" + NL +
"    for name in _vocab_words():" + NL +
"        n = len(name)" + NL +
"        if n < 2 or n > len(text):" + NL +
"            continue" + NL +
"        target = _py(name)" + NL +
"        best, best_seg = 0.0, ''" + NL +
"        for i in range(len(text) - n + 1):" + NL +
"            seg = text[i:i + n]" + NL +
"            if seg == name:" + NL +
"                best, best_seg = 1.0, seg" + NL +
"                break" + NL +
"            score = SequenceMatcher(None, _py(seg), target).ratio()" + NL +
"            if score > best:" + NL +
"                best, best_seg = score, seg" + NL +
"        if best >= 0.8 and best_seg and best_seg != name:" + NL +
"            results.append({'name': name, 'score': round(best, 2)," + NL +
"                            'corrected': text.replace(best_seg, name, 1)})" + NL +
"    results.sort(key=lambda x: -x['score'])" + NL +
"    return jsonify({'code': 200, 'msg': 'success', 'data': results[:3]})" + NL + NL + NL)
    marker = "@app.post('/agent/chat')"
    assert marker in s
    s = s.replace(marker, block + marker, 1)
    open(p, "w", encoding="utf-8", newline="").write(s)
    print("候选匹配接口已加入")