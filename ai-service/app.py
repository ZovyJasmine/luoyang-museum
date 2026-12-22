# -*- coding: utf-8 -*-
"""
拍照识别服务（CLIP 视觉特征比对）。

- 启动时加载 ONNX 视觉编码器和 63 件馆藏文物的特征库
- POST /recognize：上传一张图片，返回最相似的 5 件文物
- 端口 8081，供 Spring Boot 后端内部调用

运行：
    set PYTHONPATH=D:\毕业设计\.pylibs
    python app.py
"""
import io
import tempfile
import time as _time
from difflib import SequenceMatcher
import json
import os

import numpy as np
import onnxruntime as ort
from PIL import Image
from flask import Flask, Response, jsonify, request

# 视觉编码器：DINOv2-base（768 维，细粒度区分强于 CLIP）
BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'build', 'models', 'dinov2-base')
BASE = os.path.abspath(BASE)

cfg = json.load(open(os.path.join(BASE, 'preprocessor_config.json'), encoding='utf-8'))
RESIZE = cfg['size']['shortest_edge'] if isinstance(cfg.get('size'), dict) else 256
CROP = cfg['crop_size']['height'] if isinstance(cfg.get('crop_size'), dict) else 224
MEAN = np.array(cfg['image_mean'], dtype=np.float32)
STD = np.array(cfg['image_std'], dtype=np.float32)

META = json.load(open(os.path.join(BASE, 'features_meta.json'), encoding='utf-8'))
FEATS = np.load(os.path.join(BASE, 'features.npy'))          # (63, 768)，已归一化
ITEMS = META['items']

# 颜色特征库（HSV 直方图，72 维）。缺失时自动退化为纯 DINOv2 检索，不影响启动
try:
    COLOR = np.load(os.path.join(BASE, 'color_features.npy'))
    COLOR = COLOR / (np.linalg.norm(COLOR, axis=1, keepdims=True) + 1e-8)
except Exception:
    COLOR = None
# 颜色权重：0.30 是在 63 件文物、5 类模拟游客照片上网格搜索得到的最优区间
W_COLOR = 0.30 if COLOR is not None else 0.0
SESSION = ort.InferenceSession(os.path.join(BASE, 'onnx_model.onnx'),
                               providers=['CPUExecutionProvider'])
INAME = SESSION.get_inputs()[0].name

app = Flask(__name__)


@app.after_request
def add_cors(resp):
    resp.headers['Access-Control-Allow-Origin'] = '*'
    resp.headers['Access-Control-Allow-Headers'] = '*'
    resp.headers['Access-Control-Allow-Methods'] = '*'
    return resp


def _normalize_arr(a):
    return ((a - MEAN) / STD).transpose(2, 0, 1)


def preprocess(img):
    """单视角预处理（中心裁剪），保留给旧脚本调用。"""
    img = img.convert('RGB')
    w, h = img.size
    if w < h:
        nw, nh = RESIZE, max(RESIZE, int(h * RESIZE / w))
    else:
        nw, nh = max(RESIZE, int(w * RESIZE / h)), RESIZE
    img = img.resize((nw, nh), Image.BICUBIC)
    l, t = (nw - CROP) // 2, (nh - CROP) // 2
    a = np.asarray(img.crop((l, t, l + CROP, t + CROP)), dtype=np.float32) / 255.0
    return _normalize_arr(a)[None]


def crop_views(img):
    """裁出 6 个视角（中心 + 四角 + 整图），返回 uint8 数组列表。

    游客照片里文物常常不在画面正中、只占画面一部分，单次中心裁剪
    容易只剩背景；多取几个视角，对偏移和缩放的鲁棒性更好。
    """
    img = img.convert('RGB')
    w, h = img.size
    if w < h:
        nw, nh = RESIZE, max(RESIZE, int(h * RESIZE / w))
    else:
        nw, nh = max(RESIZE, int(w * RESIZE / h)), RESIZE
    img = img.resize((nw, nh), Image.BICUBIC)

    # 四角与中心；RESIZE(256) > CROP(224)，所以坐标不会为负
    coords = [
        ((nw - CROP) // 2, (nh - CROP) // 2),
        (0, 0),
        (nw - CROP, 0),
        (0, nh - CROP),
        (nw - CROP, nh - CROP),
    ]
    views = [np.asarray(img.crop((x, y, x + CROP, y + CROP)), dtype=np.uint8) for x, y in coords]
    # 整图缩放到 224：文物偏小、四周大量背景时，这一路更接近全局信息
    views.append(np.asarray(img.resize((CROP, CROP), Image.BICUBIC), dtype=np.uint8))
    return views


def dino_batch(views):
    """把裁切视图转成模型输入张量，形状 (6, 3, 224, 224)。"""
    return np.stack([_normalize_arr(v.astype(np.float32) / 255.0) for v in views])


def preprocess_multi(img):
    """多视角预处理（兼容旧调用），返回 (6, 3, 224, 224)。"""
    return dino_batch(crop_views(img))


def color_feature(views, nb_h=18, nb_s=4, weight_pow=2.0):
    """HSV 二维直方图（色相 18 × 饱和度 4 = 72 维）。

    用饱和度平方做权重：灰墙、白底这类低饱和背景贡献接近 0，
    相当于自动"忽略背景、只看文物颜色"，这对区分釉色不同的三彩器很有效。
    直方图开方后归一化（Hellinger），避免某个主色把其余色相全压没。
    """
    hist = np.zeros(nb_h * nb_s, dtype=np.float64)
    for v in views:
        hsv = np.asarray(Image.fromarray(v).convert('HSV'), dtype=np.float32)
        hb = (hsv[..., 0] * nb_h // 256).astype(np.int32).ravel()
        sb = (hsv[..., 1] * nb_s // 256).astype(np.int32).ravel()
        w = ((hsv[..., 1] / 255.0) ** weight_pow).ravel()
        hist += np.bincount(hb * nb_s + sb, weights=w, minlength=nb_h * nb_s)
    hist /= (hist.sum() + 1e-8)
    h = np.sqrt(hist)
    return h / (np.linalg.norm(h) + 1e-8)


@app.get('/health')
def health():
    return jsonify({'code': 200, 'msg': 'ok',
                    'data': {'items': len(ITEMS), 'dim': int(FEATS.shape[1]),
                             'color': COLOR is not None, 'wColor': W_COLOR}})


@app.post('/recognize')
def recognize():
    f = request.files.get('file')
    if f is None:
        return jsonify({'code': 400, 'msg': '没有收到图片文件', 'data': None}), 400
    try:
        img = Image.open(io.BytesIO(f.read()))
    except Exception:
        return jsonify({'code': 400, 'msg': '图片无法识别，请换一张', 'data': None}), 400

    views = crop_views(img)
    # 6 个视角一次前向，各自归一化后取平均，再归一化得到最终查询向量
    out = SESSION.run(None, {INAME: dino_batch(views)})[0]
    vecs = out[:, 0, :] if out.ndim == 3 else out
    vecs = vecs / (np.linalg.norm(vecs, axis=1, keepdims=True) + 1e-8)
    v = vecs.mean(axis=0)
    v = v / (np.linalg.norm(v) + 1e-8)
    sims = FEATS @ v
    if W_COLOR > 0:
        # 形状相似但颜色不同的文物，靠颜色直方图再拉一次差距
        sims = (1.0 - W_COLOR) * sims + W_COLOR * (COLOR @ color_feature(views))
    order = np.argsort(-sims)[:5]
    data = []
    for idx in order:
        it = ITEMS[int(idx)]
        data.append({
            'id': it['id'],
            'name': it['name'],
            'coverUrl': it['cover'],
            'score': round(float(sims[int(idx)]), 4),
        })
    return jsonify({'code': 200, 'msg': 'success', 'data': data})


# ============================================================
# 智能体：文物导览助手
#
# 流程：问题 -> Qwen3 输出检索条件 JSON -> 调用后端接口查数据
#       -> Qwen3 把结果组织成讲解口吻 -> 返回
# 关键：请求必须带 think=False，否则 Qwen3 的思考过程会吃掉全部 token。
# ============================================================
import urllib.parse
import urllib.request

OLLAMA = 'http://127.0.0.1:11434/api/chat'
BACKEND = 'http://127.0.0.1:8080'
MODEL = 'qwen3:4b'

INTENT_SCHEMA = {
    'type': 'object',
    'properties': {
        'intent': {'type': 'string', 'enum': ['search', 'detail', 'site', 'semantic', 'chat']},
        'dynasty': {'type': 'string'},
        'category': {'type': 'string'},
        'keyword': {'type': 'string'},
    },
    'required': ['intent', 'dynasty', 'category', 'keyword'],
}

INTENT_PROMPT = """你是洛阳博物馆的文物检索助手。把用户问题转成检索条件 JSON，不要解释。

intent 取值：
- search：按朝代、分类或关键词找一批文物
- detail：问某一件具体文物的情况
- 【重要】「它们」「这些」「刚才那些」「它」优先指代**最近一轮**提到的内容；
  即使更早的轮次里提过别的分类，也不要沿用更早的条件，除非用户明确说出那个分类或名称；
- 用户说「它们」「这些」时指代上一轮的**多件**文物，不要收窄成一件；
  如果上一轮是按朝代/分类查出的一批，就沿用上一轮的条件
- site：按出土地/遗址找文物
- semantic：按主题、用途或特征描述找文物（如「和丝绸之路有关的」「造型奇特的」「适合小朋友看的」）
- chat：打招呼，或与文物无关

dynasty 只能从下面选一个，没有就填空字符串：
夏 商 西周 春秋 战国 秦 汉 西汉 东汉 曹魏 西晋 北朝 北魏 隋 唐 宋 金 元 明 清

category 只能从下面选一个，没有就填空字符串：
青铜器 陶器 瓷器 玉器 佛教造像 石刻

领域常识：
- 唐三彩是陶器，不是瓷器
- 玉蝉、玉龙、玉璧、玉璋、玉戈、玛瑙器都属于玉器
- 佛面像、菩萨像、弥勒像属于佛教造像
- 瓦当、画像砖、石虎、石辟邪、石经属于石刻

示例：
问：唐代有哪些唐三彩？
答：{"intent":"search","dynasty":"唐","category":"陶器","keyword":"三彩"}
问：商代青铜器有哪些？
答：{"intent":"search","dynasty":"商","category":"青铜器","keyword":""}
问：母鼓铜方罍是什么年代的？
答：{"intent":"detail","dynasty":"","category":"","keyword":"母鼓铜方罍"}
问：偃师出土了哪些文物？
答：{"intent":"site","dynasty":"","category":"","keyword":"偃师"}
问：你好
答：{"intent":"chat","dynasty":"","category":"","keyword":""}
（上下文示例）上一轮问：唐代有哪些唐三彩？
问：它们都是在哪出土的？
答：{"intent":"search","dynasty":"唐","category":"陶器","keyword":"三彩"}
"""

ANSWER_SCHEMA = {"type": "object", "properties": {"answer": {"type": "string"}}, "required": ["answer"]}

ANSWER_PROMPT = """/no_think
用 2 到 3 句话回答，口语化，只用下面资料里的信息，不要编造。
只输出 JSON：{{"answer":"你的回答"}}

问题：{question}

资料：
{context}
"""

_CATS = {}


def _http_json(url, timeout=20):
    return json.loads(urllib.request.urlopen(url, timeout=timeout).read().decode('utf-8'))


def _post_json(url, payload, timeout=180):
    req = urllib.request.Request(url, data=json.dumps(payload).encode('utf-8'),
                                 headers={'Content-Type': 'application/json'})
    return json.loads(urllib.request.urlopen(req, timeout=timeout).read().decode('utf-8'))


def _llm(messages, fmt=None, max_tokens=400):
    # Qwen3 必须把 /no_think 放在 system 开头，配合 think=False 才能真正关闭思考
    messages = [dict(m) for m in messages]
    prefix = '/no_think' + chr(10)
    if messages and messages[0].get('role') == 'system':
        if not str(messages[0].get('content', '')).startswith('/no_think'):
            messages[0]['content'] = prefix + str(messages[0].get('content', ''))
    else:
        messages.insert(0, {'role': 'system', 'content': prefix + '你是洛阳博物馆的讲解员，严格按用户要求只输出 JSON，不要输出任何思考过程。'})
    body = {
        'model': MODEL,
        'messages': messages,
        'stream': False,
        'think': False,
        'options': {'temperature': 0.2, 'num_predict': max_tokens},
    }
    if fmt:
        body['format'] = fmt
    r = _post_json(OLLAMA, body)
    return (r.get('message') or {}).get('content', '')


def _categories():
    global _CATS
    if _CATS:
        return _CATS
    try:
        for t in ('dynasty', 'category'):
            d = _http_json(BACKEND + '/api/categories?type=' + t)
            _CATS[t] = {x['name']: x['id'] for x in d.get('data') or []}
    except Exception:
        _CATS = {'dynasty': {}, 'category': {}}
    return _CATS


def _search_relics(cond, size=20):
    cats = _categories()
    params = {'page': 1, 'size': size, 'sort': 'default'}
    did = cats['dynasty'].get(cond.get('dynasty') or '')
    cid = cats['category'].get(cond.get('category') or '')
    if did:
        params['dynastyId'] = did
    if cid:
        params['categoryId'] = cid
    kw = (cond.get('keyword') or '').strip()
    # 按文物等级查询：列表接口不支持 level 条件，取全量后本地过滤
    for word, lv in (('一级', 1), ('二级', 2), ('三级', 3)):
        if word in kw:
            data = _http_json(BACKEND + '/api/relics?page=1&size=100')
            recs = (data.get('data') or {}).get('records') or []
            return [r for r in recs if r.get('level') == lv]
    if kw:
        params['keyword'] = kw
    data = _http_json(BACKEND + '/api/relics?' + urllib.parse.urlencode(params))
    return (data.get('data') or {}).get('records') or []


def _search_sites(keyword):
    keyword = (keyword or '').strip()
    if not keyword:
        return []
    data = _http_json(BACKEND + '/api/sites')
    hits = []
    for s in data.get('data') or []:
        if keyword in s['name'] or any(keyword in i['name'] for i in s.get('items') or []):
            hits.append(s)
    return hits[:3]


def _format_context(relics, sites=None):
    lines = []
    shown = relics[:8]
    if len(relics) > len(shown):
        lines.append('共检索到 %d 件文物，以下列出前 %d 件：' % (len(relics), len(shown)))
    for i, r in enumerate(shown, 1):
        lines.append('%d. %s（%s·%s），出土于%s。%s'
                     % (i, r.get('name'), r.get('dynastyName') or '', r.get('categoryName') or '',
                        r.get('provenance') or '不详', r.get('summary') or ''))
    if sites:
        names = '、'.join('%s（%d 件）' % (s['name'], s.get('relicCount') or len(s.get('items') or [])) for s in sites)
        lines.append('出土地点：' + names)
    return '\n'.join(lines) if lines else '（没有检索到相关文物）'


def _brief(records):
    return [{'id': r.get('id'), 'name': r.get('name'), 'dynastyName': r.get('dynastyName'),
             'categoryName': r.get('categoryName'), 'coverUrl': r.get('coverUrl'),
             'summary': r.get('summary')} for r in records[:6]]


# ---------- RAG 语义检索 ----------

_RAG = {'ready': False}
QUERY_PREFIX = '为这个句子生成表示以用于检索相关文章：'

def _init_rag():
    try:
        from tokenizers import Tokenizer
        base = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'build', 'models', 'bge-small-zh'))
        tok = Tokenizer.from_file(os.path.join(base, 'tokenizer.json'))
        tok.enable_truncation(max_length=512)
        sess = ort.InferenceSession(os.path.join(base, 'model.onnx'), providers=['CPUExecutionProvider'])
        feats = np.load(os.path.join(base, 'relic_index.npy'))
        meta = json.load(open(os.path.join(base, 'relic_index.json'), encoding='utf-8'))
        _RAG.update({'ready': True, 'tok': tok, 'sess': sess,
                     'names': [i.name for i in sess.get_inputs()],
                     'feats': feats, 'meta': meta})
        print('RAG 索引加载完成: %d 条, %s' % (len(meta), feats.shape), flush=True)
    except Exception as e:
        print('RAG 索引加载失败:', e, flush=True)

_init_rag()

def _embed_query(text):
    e = _RAG['tok'].encode(QUERY_PREFIX + text)
    feeds = {'input_ids': np.array([e.ids], dtype=np.int64),
             'attention_mask': np.array([e.attention_mask], dtype=np.int64)}
    if 'token_type_ids' in _RAG['names']:
        feeds['token_type_ids'] = np.zeros((1, len(e.ids)), dtype=np.int64)
    v = _RAG['sess'].run(None, feeds)[0][0][0]
    return v / (np.linalg.norm(v) + 1e-8)

def _semantic_relics(question, topk=5, min_score=0.38):
    if not _RAG.get('ready'):
        return []
    sims = _RAG['feats'] @ _embed_query(question)
    out = []
    for i in np.argsort(-sims)[:topk]:
        if float(sims[i]) < min_score:
            break
        m = _RAG['meta'][int(i)]
        out.append({'id': m['id'], 'name': m['name'],
                    'dynastyName': m['dynasty'], 'categoryName': m['category'],
                    'coverUrl': m['coverUrl'], 'summary': m['summary'],
                    'provenance': m['provenance'], 'score': float(sims[i])})
    return out


def _sse(obj):
    return 'data: ' + json.dumps(obj, ensure_ascii=False) + chr(10) + chr(10)


# ==================== Function Calling ====================

TOOL_MODEL = 'qwen2.5:3b'

TOOLS = [
    {'type': 'function', 'function': {
        'name': 'search_relics',
        'description': '按朝代、文物分类或关键词检索洛阳博物馆的文物列表',
        'parameters': {'type': 'object', 'properties': {
            'dynasty': {'type': 'string', 'description': '朝代，如 唐、商、西周；不确定就留空'},
            'category': {'type': 'string', 'description': '文物分类：青铜器/陶器/瓷器/玉器/佛教造像/石刻'},
            'keyword': {'type': 'string', 'description': '关键词，如 三彩、玉龙'}}}}},
    {'type': 'function', 'function': {
        'name': 'get_relic_detail',
        'description': '查询某一件具体文物的详细资料（年代、尺寸、出土地、介绍）',
        'parameters': {'type': 'object', 'properties': {
            'name': {'type': 'string', 'description': '文物名称'}}, 'required': ['name']}}},
    {'type': 'function', 'function': {
        'name': 'query_sites',
        'description': '按出土地名称查询该地点出土了哪些文物',
        'parameters': {'type': 'object', 'properties': {
            'keyword': {'type': 'string', 'description': '出土地名称，如 偃师、孟津'}}, 'required': ['keyword']}}},
    {'type': 'function', 'function': {
        'name': 'semantic_search',
        'description': '按主题或特征描述做语义检索，如「和丝绸之路有关的」「造型奇特的」',
        'parameters': {'type': 'object', 'properties': {
            'query': {'type': 'string', 'description': '用户的主题描述'}}, 'required': ['query']}}},
]

DYNASTY_ALIAS = {'唐代': '唐', '商代': '商', '夏代': '夏', '秦代': '秦', '隋代': '隋',
                 '宋代': '宋', '金代': '金', '元代': '元', '明代': '明', '清代': '清',
                 '北宋': '宋', '南宋': '宋'}
VALID_CATEGORIES = ('青铜器', '陶器', '瓷器', '玉器', '佛教造像', '石刻')

def _norm_dynasty(v):
    v = (v or '').strip()
    return DYNASTY_ALIAS.get(v, v)

def _norm_category(v):
    v = (v or '').strip()
    return v if v in VALID_CATEGORIES else ''

def _chat_tools(messages, tools=None, max_tokens=200, stream=False):
    body = {'model': TOOL_MODEL, 'messages': messages, 'stream': stream,
            'options': {'temperature': 0.2, 'num_predict': max_tokens}}
    if tools:
        body['tools'] = tools
    req = urllib.request.Request(OLLAMA, data=json.dumps(body).encode('utf-8'),
                                 headers={'Content-Type': 'application/json'})
    if stream:
        return urllib.request.urlopen(req, timeout=180)
    return json.loads(urllib.request.urlopen(req, timeout=180).read().decode('utf-8'))


def _execute_tool(name, args):
    args = args or {}
    try:
        if name == 'search_relics':
            cond = {'dynasty': _norm_dynasty(args.get('dynasty')),
                    'category': _norm_category(args.get('category')),
                    'keyword': (args.get('keyword') or '').strip()}
            relics = _search_relics(cond)
            if len(relics) < 3 and cond['keyword']:
                seen = set(r.get('id') for r in relics)
                relics += [r for r in _semantic_relics(cond['keyword']) if r.get('id') not in seen]
            return {'count': len(relics), 'relics': _context_items(relics)}, relics, cond
        if name == 'get_relic_detail':
            cond = {'dynasty': '', 'category': '', 'keyword': (args.get('name') or '').strip()}
            relics = _search_relics(cond, size=3)
            return {'relics': _context_items(relics)}, relics, cond
        if name == 'query_sites':
            sites = _search_sites(args.get('keyword'))
            relics = [i for st in sites for i in (st.get('items') or [])]
            site_cond = {'intent': 'site', 'keyword': (args.get('keyword') or '').strip(),
                         'dynasty': '', 'category': ''}
            return {'sites': [{'name': st['name'], 'count': len(st.get('items') or [])} for st in sites],
                    'relics': _context_items(relics)}, relics, site_cond
        if name == 'semantic_search':
            relics = _semantic_relics((args.get('query') or '').strip())
            return {'relics': _context_items(relics)}, relics, None
    except Exception as e:
        return {'error': str(e)[:80]}, [], None
    return {'error': 'unknown tool'}, [], None

def _context_items(relics):
    return [{'name': r.get('name'), 'dynasty': r.get('dynastyName'), 'category': r.get('categoryName'),
             'provenance': r.get('provenance'), 'summary': r.get('summary')} for r in relics[:10]]

AGENT_PROMPT = ('你是洛阳博物馆的文物讲解助手。需要文物数据时调用工具；'
                '不需要数据（如打招呼）就直接回答。不要编造资料里没有的信息。')

ANSWER_HINT = ('请根据上面工具返回的结果，用 2-4 句话口语化地回答用户，'
               '只使用结果里的信息，不要编造，不要列编号，不要用 Markdown。')


PRONOUN_WORDS = ('它们', '这些', '那些', '它', '这件', '那件', '刚才')

def _is_pronoun_query(question):
    return any(w in (question or '') for w in PRONOUN_WORDS)

def _trim_history(history, rounds=1, max_len=120):
    if not history:
        return []
    out = []
    for m in history[-rounds * 2:]:
        role = m.get('role') or m.get('speaker') or 'user'
        content = (m.get('content') or '').strip()
        if role not in ('user', 'assistant'):
            role = 'user'
        if role == 'assistant' and len(content) > max_len:
            content = content[:max_len] + '…'
        if content:
            out.append({'role': role, 'content': content})
    return out

def _parse_conditions(v):
    if not v:
        return None
    if isinstance(v, str):
        try:
            return json.loads(v)
        except Exception:
            return None
    return v if isinstance(v, dict) else None

def _intent_of(tool_name):
    return {'search_relics': 'search', 'get_relic_detail': 'detail',
            'query_sites': 'site', 'semantic_search': 'semantic'}.get(tool_name, 'search')

def _dedup(relics):
    seen, out = set(), []
    for r in relics:
        rid = r.get('id')
        if rid in seen:
            continue
        seen.add(rid)
        out.append(r)
    return out


@app.get('/similar/<int:relic_id>')
def similar_relics(relic_id):
    """按向量相似度找同馆其他文物（看了这件还看）。"""
    if not _RAG.get('ready'):
        return jsonify({'code': 200, 'msg': 'success', 'data': []})
    meta = _RAG['meta']
    idx = next((i for i, m in enumerate(meta) if m.get('id') == relic_id), None)
    if idx is None:
        return jsonify({'code': 200, 'msg': 'success', 'data': []})
    sims = _RAG['feats'] @ _RAG['feats'][idx]
    out = []
    for i in np.argsort(-sims):
        if int(i) == idx or float(sims[i]) < 0.45:
            continue
        m = meta[int(i)]
        out.append({'id': m['id'], 'name': m['name'], 'dynastyName': m['dynasty'],
                    'categoryName': m['category'], 'coverUrl': m['coverUrl'],
                    'summary': m['summary'], 'score': round(float(sims[i]), 3)})
        if len(out) >= 6:
            break
    return jsonify({'code': 200, 'msg': 'success', 'data': out})


# ==================== 语音识别（本地 Whisper）====================

_WHISPER = {'model': None}

ASR_PROMPT = ('以下是关于洛阳博物馆文物的提问，可能涉及朝代、唐三彩、青铜器、玉器、' 
              '佛教造像、石刻、出土地等术语。')

def _get_whisper():
    if _WHISPER['model'] is None:
        from faster_whisper import WhisperModel
        # 用 base 模型：转写约 0.7 秒，远快于 small/medium；
        # 准确率一般，但识别结果直接填进输入框，用户可以自己改
        root = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                            '..', 'build', 'models', 'whisper'))
        _WHISPER['model'] = WhisperModel('base', device='cpu', compute_type='int8',
                                         download_root=root)
        print('Whisper 模型加载完成', flush=True)
    return _WHISPER['model']

@app.post('/asr')
def asr():
    f = request.files.get('file')
    if f is None:
        return jsonify({'code': 400, 'msg': '没有收到音频', 'data': None}), 400
    tmp = os.path.join(tempfile.gettempdir(), 'asr_%d.webm' % int(_time.time() * 1000))
    f.save(tmp)
    try:
        model = _get_whisper()
        segs, _ = model.transcribe(tmp, language='zh', beam_size=5, vad_filter=True,
                                   initial_prompt=ASR_PROMPT)
        text = ''.join(x.text for x in segs).strip()
    except Exception as e:
        return jsonify({'code': 500, 'msg': '语音识别失败：' + str(e)[:60], 'data': None}), 500
    finally:
        try:
            os.remove(tmp)
        except Exception:
            pass
    return jsonify({'code': 200, 'msg': 'success', 'data': {'text': text}})


# ==================== 识别结果候选词（拼音匹配）====================

_VOCAB = {'ready': False, 'words': []}

def _py(s):
    from pypinyin import lazy_pinyin
    return ''.join(lazy_pinyin(s or ''))

def _vocab_words():
    if _VOCAB['ready']:
        return _VOCAB['words']
    words = [m['name'] for m in _RAG.get('meta') or []]
    try:
        for t in ('dynasty', 'category'):
            d = _http_json(BACKEND + '/api/categories?type=' + t)
            words += [x['name'] for x in (d.get('data') or [])]
        sites = _http_json(BACKEND + '/api/sites')
        words += [x['name'] for x in (sites.get('data') or [])]
        # 县级地名单独加，完整地址里匹配不到
        words += ['偃师', '孟津', '伊川', '洛宁', '新安', '宜阳', '嵩县', '栾川', '汝阳', '洛阳']
    except Exception:
        pass
    _VOCAB.update({'ready': True, 'words': words})
    return words

@app.get('/suggest')
def suggest():
    text = (request.args.get('text') or '').strip()
    if not text:
        return jsonify({'code': 200, 'msg': 'success', 'data': []})
    results = []
    for name in _vocab_words():
        n = len(name)
        if n < 2 or n > len(text):
            continue
        target = _py(name)
        best, best_seg = 0.0, ''
        for i in range(len(text) - n + 1):
            seg = text[i:i + n]
            if seg == name:
                best, best_seg = 1.0, seg
                break
            score = SequenceMatcher(None, _py(seg), target).ratio()
            if score > best:
                best, best_seg = score, seg
        # 2 字词太容易误匹配（如「饰出」→「石虎」），要求拼音完全一致
        threshold = 1.0 if n <= 2 else 0.8
        if best >= threshold and best_seg and best_seg != name:
            results.append({'name': name, 'score': round(best, 2),
                            'corrected': text.replace(best_seg, name, 1)})
    results.sort(key=lambda x: -x['score'])
    return jsonify({'code': 200, 'msg': 'success', 'data': results[:3]})


@app.post('/agent/chat')
def agent_chat():
    payload = request.get_json(silent=True) or {}
    question = (payload.get('question') or '').strip()
    history = payload.get('history') or []
    last_conditions = _parse_conditions(payload.get('lastConditions'))
    if not question:
        return jsonify({'code': 400, 'msg': '问题不能为空', 'data': None}), 400

    msgs = [{'role': 'system', 'content': AGENT_PROMPT}]
    msgs += _trim_history(history, rounds=1, max_len=100)
    msgs.append({'role': 'user', 'content': question})

    # 指代词直接复用上一轮条件，不让模型猜
    if _is_pronoun_query(question) and last_conditions:
        reuse_tool = 'query_sites' if last_conditions.get('intent') == 'site' else 'search_relics'
        tool_calls = [{'function': {'name': reuse_tool, 'arguments': last_conditions}}]
        assistant_msg = {'role': 'assistant', 'content': '', 'tool_calls': tool_calls}
        cond_used = last_conditions
        intent_hint = 'search'
    else:
        r1 = _chat_tools(msgs, TOOLS, max_tokens=200)
        assistant_msg = r1.get('message') or {}
        tool_calls = assistant_msg.get('tool_calls') or []
        cond_used = None
        intent_hint = 'chat'

    if not tool_calls:
        answer = (assistant_msg.get('content') or '').strip() or '你好，我是洛阳博物馆的讲解员助手。'
        return jsonify({'code': 200, 'msg': 'success',
                        'data': {'answer': answer, 'intent': 'chat',
                                 'conditions': None, 'relics': []}})

    msgs.append(assistant_msg)
    relics_all = []
    for tc in tool_calls:
        fn = tc.get('function') or {}
        name = fn.get('name')
        args = fn.get('arguments') or {}
        if isinstance(args, str):
            try:
                args = json.loads(args)
            except Exception:
                args = {}
        result, relics, cond = _execute_tool(name, args)
        msgs.append({'role': 'tool', 'content': json.dumps(result, ensure_ascii=False)})
        relics_all += relics
        cond_used = cond_used or cond
        intent_hint = _intent_of(name)

    msgs.append({'role': 'user', 'content': ANSWER_HINT})
    r2 = _chat_tools(msgs, None, max_tokens=300)
    answer = ((r2.get('message') or {}).get('content') or '').strip()
    if not answer:
        answer = '抱歉，我暂时没有找到相关内容，你可以换个说法再问我。'

    return jsonify({'code': 200, 'msg': 'success',
                    'data': {'answer': answer, 'intent': intent_hint,
                             'conditions': cond_used, 'relics': _brief(_dedup(relics_all))}})


@app.get('/agent/chat/stream')
def agent_chat_stream():
    question = (request.args.get('question') or '').strip()
    try:
        history = json.loads(request.args.get('history') or '[]')
    except Exception:
        history = []
    last_conditions = _parse_conditions(request.args.get('lastConditions'))

    def gen():
        if not question:
            yield _sse({'type': 'error', 'message': '问题不能为空'})
            return

        msgs = [{'role': 'system', 'content': AGENT_PROMPT}]
        msgs += _trim_history(history, rounds=1, max_len=100)
        msgs.append({'role': 'user', 'content': question})

        if _is_pronoun_query(question) and last_conditions:
            reuse_tool = 'query_sites' if last_conditions.get('intent') == 'site' else 'search_relics'
            tool_calls = [{'function': {'name': reuse_tool, 'arguments': last_conditions}}]
            assistant_msg = {'role': 'assistant', 'content': '', 'tool_calls': tool_calls}
            cond_used = last_conditions
            intent_hint = 'search'
        else:
            r1 = _chat_tools(msgs, TOOLS, max_tokens=200)
            assistant_msg = r1.get('message') or {}
            tool_calls = assistant_msg.get('tool_calls') or []
            cond_used = None
            intent_hint = 'chat'

        if not tool_calls:
            answer = (assistant_msg.get('content') or '').strip() or '你好，我是洛阳博物馆的讲解员助手。'
            yield _sse({'type': 'meta', 'intent': 'chat', 'conditions': None})
            yield _sse({'type': 'delta', 'text': answer})
            yield _sse({'type': 'done'})
            return

        msgs.append(assistant_msg)
        relics_all = []
        for tc in tool_calls:
            fn = tc.get('function') or {}
            name = fn.get('name')
            args = fn.get('arguments') or {}
            if isinstance(args, str):
                try:
                    args = json.loads(args)
                except Exception:
                    args = {}
            result, relics, cond = _execute_tool(name, args)
            msgs.append({'role': 'tool', 'content': json.dumps(result, ensure_ascii=False)})
            relics_all += relics
            cond_used = cond_used or cond
            intent_hint = _intent_of(name)

        unique = _dedup(relics_all)
        yield _sse({'type': 'meta', 'intent': intent_hint, 'conditions': cond_used})
        if unique:
            yield _sse({'type': 'relics', 'items': _brief(unique)})

        msgs.append({'role': 'user', 'content': ANSWER_HINT})
        try:
            with _chat_tools(msgs, None, max_tokens=300, stream=True) as r:
                for line in r:
                    if not line.strip():
                        continue
                    obj = json.loads(line)
                    piece = (obj.get('message') or {}).get('content', '')
                    if piece:
                        yield _sse({'type': 'delta', 'text': piece})
                    if obj.get('done'):
                        break
        except Exception as e:
            yield _sse({'type': 'error', 'message': str(e)[:80]})
            return

        yield _sse({'type': 'done'})

    return Response(gen(), mimetype='text/event-stream',
                    headers={'Cache-Control': 'no-cache', 'X-Accel-Buffering': 'no'})


if __name__ == '__main__':
    # 启动时同步预热 Whisper：启动慢几秒，但第一次语音请求不用等 20 秒
    try:
        print('预热 Whisper 模型...', flush=True)
        _get_whisper()
    except Exception as e:
        print('Whisper 预热失败:', e, flush=True)
    print('特征库: %d 件, 维度 %d' % (len(ITEMS), FEATS.shape[1]), flush=True)
    app.run(host='0.0.0.0', port=8081, threaded=True)
