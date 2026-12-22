p = r"D:\毕业设计\ai-service\app.py"
s = open(p, encoding="utf-8").read()

if "/similar/" in s:
    print("已存在")
else:
    NL = chr(10)
    block = (
"@app.get('/similar/<int:relic_id>')" + NL +
"def similar_relics(relic_id):" + NL +
"    \"\"\"按向量相似度找同馆其他文物（看了这件还看）。\"\"\"" + NL +
"    if not _RAG.get('ready'):" + NL +
"        return jsonify({'code': 200, 'msg': 'success', 'data': []})" + NL +
"    meta = _RAG['meta']" + NL +
"    idx = next((i for i, m in enumerate(meta) if m.get('id') == relic_id), None)" + NL +
"    if idx is None:" + NL +
"        return jsonify({'code': 200, 'msg': 'success', 'data': []})" + NL +
"    sims = _RAG['feats'] @ _RAG['feats'][idx]" + NL +
"    out = []" + NL +
"    for i in np.argsort(-sims):" + NL +
"        if int(i) == idx or float(sims[i]) < 0.45:" + NL +
"            continue" + NL +
"        m = meta[int(i)]" + NL +
"        out.append({'id': m['id'], 'name': m['name'], 'dynastyName': m['dynasty']," + NL +
"                    'categoryName': m['category'], 'coverUrl': m['coverUrl']," + NL +
"                    'summary': m['summary'], 'score': round(float(sims[i]), 3)})" + NL +
"        if len(out) >= 6:" + NL +
"            break" + NL +
"    return jsonify({'code': 200, 'msg': 'success', 'data': out})" + NL + NL + NL)
    marker = "@app.post('/agent/chat')"
    assert marker in s
    s = s.replace(marker, block + marker, 1)
    open(p, "w", encoding="utf-8", newline="").write(s)
    print("相似推荐接口已加入")