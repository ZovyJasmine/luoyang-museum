p = r"D:\毕业设计\ai-service\app.py"
s = open(p, encoding="utf-8").read()

if "_semantic_relics" in s:
    print("已存在 RAG 代码")
else:
    block = '''# ---------- RAG 语义检索 ----------

_RAG = {"ready": False}
QUERY_PREFIX = "为这个句子生成表示以用于检索相关文章："


def _init_rag():
    try:
        from tokenizers import Tokenizer
        base = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                            "..", "build", "models", "bge-small-zh"))
        tok = Tokenizer.from_file(os.path.join(base, "tokenizer.json"))
        tok.enable_truncation(max_length=512)
        sess = ort.InferenceSession(os.path.join(base, "model.onnx"),
                                    providers=["CPUExecutionProvider"])
        feats = np.load(os.path.join(base, "relic_index.npy"))
        meta = json.load(open(os.path.join(base, "relic_index.json"), encoding="utf-8"))
        _RAG.update({"ready": True, "tok": tok, "sess": sess,
                     "names": [i.name for i in sess.get_inputs()],
                     "feats": feats, "meta": meta})
        print("RAG 索引加载完成: %d 条, %s" % (len(meta), feats.shape), flush=True)
    except Exception as e:
        print("RAG 索引加载失败:", e, flush=True)


_init_rag()


def _embed_query(text):
    e = _RAG["tok"].encode(QUERY_PREFIX + text)
    feeds = {"input_ids": np.array([e.ids], dtype=np.int64),
             "attention_mask": np.array([e.attention_mask], dtype=np.int64)}
    if "token_type_ids" in _RAG["names"]:
        feeds["token_type_ids"] = np.zeros((1, len(e.ids)), dtype=np.int64)
    v = _RAG["sess"].run(None, feeds)[0][0][0]
    return v / (np.linalg.norm(v) + 1e-8)


def _semantic_relics(question, topk=5, min_score=0.38):
    """用 bge 中文向量检索最相关的文物；模型未就绪时返回空列表。"""
    if not _RAG.get("ready"):
        return []
    sims = _RAG["feats"] @ _embed_query(question)
    out = []
    for i in np.argsort(-sims)[:topk]:
        if float(sims[i]) < min_score:
            break
        m = _RAG["meta"][int(i)]
        out.append({"id": m["id"], "name": m["name"],
                    "dynastyName": m["dynasty"], "categoryName": m["category"],
                    "coverUrl": m["coverUrl"], "summary": m["summary"],
                    "provenance": m["provenance"], "score": float(sims[i])})
    return out


'''
    marker = "# ---------- 流式输出 ----------"
    assert marker in s
    s = s.replace(marker, block + marker, 1)
    open(p, "w", encoding="utf-8", newline="").write(s)
    print("RAG 检索模块已加入 app.py")