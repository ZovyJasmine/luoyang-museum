# -*- coding: utf-8 -*-
p = r'D:\毕业设计\ai-service\app.py'
s = open(p, encoding='utf-8').read()

agent = '''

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
        'intent': {'type': 'string', 'enum': ['search', 'detail', 'site', 'chat']},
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
- site：按出土地/遗址找文物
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
"""

ANSWER_PROMPT = """你是洛阳博物馆的讲解员，说话亲切自然。
根据下面检索到的文物资料来回答用户的问题。

要求：
1. 用 2 到 4 句话，口语化，像讲解员在给游客介绍
2. 只使用资料里的信息，绝对不要编造
3. 如果有年代、出土地，自然地带出来
4. 不要罗列编号、不要用 Markdown、不要分点
5. 资料为空时，直接说没找到，并建议换个说法

用户问题：{question}

检索到的文物资料：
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


def _search_relics(cond, size=6):
    cats = _categories()
    params = {'page': 1, 'size': size, 'sort': 'default'}
    did = cats['dynasty'].get(cond.get('dynasty') or '')
    cid = cats['category'].get(cond.get('category') or '')
    if did:
        params['dynastyId'] = did
    if cid:
        params['categoryId'] = cid
    kw = (cond.get('keyword') or '').strip()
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
    for i, r in enumerate(relics, 1):
        lines.append('%d. %s（%s·%s），出土于%s。%s'
                     % (i, r.get('name'), r.get('dynastyName') or '', r.get('categoryName') or '',
                        r.get('provenance') or '不详', r.get('summary') or ''))
    if sites:
        names = '、'.join('%s（%d 件）' % (s['name'], s.get('relicCount') or len(s.get('items') or [])) for s in sites)
        lines.append('出土地点：' + names)
    return '\\n'.join(lines) if lines else '（没有检索到相关文物）'


def _brief(records):
    return [{'id': r.get('id'), 'name': r.get('name'), 'dynastyName': r.get('dynastyName'),
             'categoryName': r.get('categoryName'), 'coverUrl': r.get('coverUrl'),
             'summary': r.get('summary')} for r in records[:6]]


@app.post('/agent/chat')
def agent_chat():
    payload = request.get_json(silent=True) or {}
    question = (payload.get('question') or '').strip()
    if not question:
        return jsonify({'code': 400, 'msg': '问题不能为空', 'data': None}), 400

    # 1) 意图识别
    try:
        raw = _llm([{'role': 'system', 'content': INTENT_PROMPT},
                    {'role': 'user', 'content': question}],
                   fmt=INTENT_SCHEMA, max_tokens=120)
        cond = json.loads(raw)
    except Exception:
        cond = {'intent': 'chat', 'dynasty': '', 'category': '', 'keyword': question}

    intent = cond.get('intent', 'chat')
    relics, sites = [], []

    # 2) 按意图查数据
    try:
        if intent == 'search':
            relics = _search_relics(cond)
        elif intent == 'detail':
            if not cond.get('keyword'):
                cond['keyword'] = question
            relics = _search_relics(cond, size=2)
        elif intent == 'site':
            sites = _search_sites(cond.get('keyword') or question)
            for s in sites:
                relics.extend(s.get('items') or [])
            relics = relics[:8]
    except Exception:
        relics, sites = [], []

    # 3) 组织回答
    if intent == 'chat' and not relics:
        answer = _llm([{'role': 'system', 'content': '你是洛阳博物馆的讲解员。用一两句话友好地回答。'},
                       {'role': 'user', 'content': question}], max_tokens=160).strip()
    else:
        context = _format_context(relics, sites)
        answer = _llm([{'role': 'user', 'content': ANSWER_PROMPT.format(question=question, context=context)}],
                      max_tokens=320).strip()

    if not answer:
        answer = '抱歉，我暂时没有找到相关内容，你可以换个说法再问我。'

    return jsonify({'code': 200, 'msg': 'success',
                    'data': {'answer': answer, 'intent': intent,
                             'conditions': cond, 'relics': _brief(relics)}})
'''

marker = "if __name__ == '__main__':"
assert marker in s
s = s.replace(marker, agent.strip('\n') + '\n\n\n' + marker)
open(p, 'w', encoding='utf-8', newline='').write(s)
print('app.py 已加入智能体接口，行数', len(s.splitlines()))