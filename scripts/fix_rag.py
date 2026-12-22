p = r"D:\毕业设计\ai-service\app.py"
s = open(p, encoding="utf-8").read()
NL = chr(10)

if "_semantic_relics" in s:
    print("RAG 已存在")
else:
    block = (
"# ---------- RAG 语义检索 ----------" + NL + NL +
"_RAG = {'ready': False}" + NL +
"QUERY_PREFIX = '为这个句子生成表示以用于检索相关文章：'" + NL + NL +
"def _init_rag():" + NL +
"    try:" + NL +
"        from tokenizers import Tokenizer" + NL +
"        base = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'build', 'models', 'bge-small-zh'))" + NL +
"        tok = Tokenizer.from_file(os.path.join(base, 'tokenizer.json'))" + NL +
"        tok.enable_truncation(max_length=512)" + NL +
"        sess = ort.InferenceSession(os.path.join(base, 'model.onnx'), providers=['CPUExecutionProvider'])" + NL +
"        feats = np.load(os.path.join(base, 'relic_index.npy'))" + NL +
"        meta = json.load(open(os.path.join(base, 'relic_index.json'), encoding='utf-8'))" + NL +
"        _RAG.update({'ready': True, 'tok': tok, 'sess': sess," + NL +
"                     'names': [i.name for i in sess.get_inputs()]," + NL +
"                     'feats': feats, 'meta': meta})" + NL +
"        print('RAG 索引加载完成: %d 条, %s' % (len(meta), feats.shape), flush=True)" + NL +
"    except Exception as e:" + NL +
"        print('RAG 索引加载失败:', e, flush=True)" + NL + NL +
"_init_rag()" + NL + NL +
"def _embed_query(text):" + NL +
"    e = _RAG['tok'].encode(QUERY_PREFIX + text)" + NL +
"    feeds = {'input_ids': np.array([e.ids], dtype=np.int64)," + NL +
"             'attention_mask': np.array([e.attention_mask], dtype=np.int64)}" + NL +
"    if 'token_type_ids' in _RAG['names']:" + NL +
"        feeds['token_type_ids'] = np.zeros((1, len(e.ids)), dtype=np.int64)" + NL +
"    v = _RAG['sess'].run(None, feeds)[0][0][0]" + NL +
"    return v / (np.linalg.norm(v) + 1e-8)" + NL + NL +
"def _semantic_relics(question, topk=5, min_score=0.38):" + NL +
"    if not _RAG.get('ready'):" + NL +
"        return []" + NL +
"    sims = _RAG['feats'] @ _embed_query(question)" + NL +
"    out = []" + NL +
"    for i in np.argsort(-sims)[:topk]:" + NL +
"        if float(sims[i]) < min_score:" + NL +
"            break" + NL +
"        m = _RAG['meta'][int(i)]" + NL +
"        out.append({'id': m['id'], 'name': m['name']," + NL +
"                    'dynastyName': m['dynasty'], 'categoryName': m['category']," + NL +
"                    'coverUrl': m['coverUrl'], 'summary': m['summary']," + NL +
"                    'provenance': m['provenance'], 'score': float(sims[i])})" + NL +
"    return out" + NL + NL + NL +
"def _sse(obj):" + NL +
"    return 'data: ' + json.dumps(obj, ensure_ascii=False) + chr(10) + chr(10)" + NL + NL + NL)
    marker = "@app.post('/agent/chat')"
    assert marker in s
    s = s.replace(marker, block + marker, 1)
    open(p, "w", encoding="utf-8", newline="").write(s)
    print("RAG + _sse 已恢复")