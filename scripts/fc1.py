p = r"D:\毕业设计\ai-service\app.py"
s = open(p, encoding="utf-8").read()

if "TOOLS =" in s:
    print("已存在")
else:
    block = '''# ==================== Function Calling ====================

# 工具调用用 qwen2.5:3b：它没有思考模式，工具调用干净且快（1-7 秒）
TOOL_MODEL = "qwen2.5:3b"

TOOLS = [
    {"type": "function", "function": {
        "name": "search_relics",
        "description": "按朝代、文物分类或关键词检索洛阳博物馆的文物列表",
        "parameters": {"type": "object", "properties": {
            "dynasty": {"type": "string", "description": "朝代，如 唐、商、西周；不确定就留空"},
            "category": {"type": "string", "description": "文物分类：青铜器/陶器/瓷器/玉器/佛教造像/石刻"},
            "keyword": {"type": "string", "description": "关键词，如 三彩、玉龙"}}}}},
    {"type": "function", "function": {
        "name": "get_relic_detail",
        "description": "查询某一件具体文物的详细资料（年代、尺寸、出土地、介绍）",
        "parameters": {"type": "object", "properties": {
            "name": {"type": "string", "description": "文物名称"}}, "required": ["name"]}}},
    {"type": "function", "function": {
        "name": "query_sites",
        "description": "按出土地名称查询该地点出土了哪些文物",
        "parameters": {"type": "object", "properties": {
            "keyword": {"type": "string", "description": "出土地名称，如 偃师、孟津"}},
            "required": ["keyword"]}}},
    {"type": "function", "function": {
        "name": "semantic_search",
        "description": "按主题或特征描述做语义检索，如「和丝绸之路有关的」「造型奇特的」",
        "parameters": {"type": "object", "properties": {
            "query": {"type": "string", "description": "用户的主题描述"}},
            "required": ["query"]}}},
]

DYNASTY_ALIAS = {"唐代": "唐", "商代": "商", "夏代": "夏", "秦代": "秦", "隋代": "隋",
                 "宋代": "宋", "金代": "金", "元代": "元", "明代": "明", "清代": "清",
                 "北宋": "宋", "南宋": "宋", "东汉": "东汉", "西汉": "西汉"}
VALID_CATEGORIES = ("青铜器", "陶器", "瓷器", "玉器", "佛教造像", "石刻")


def _norm_dynasty(v):
    v = (v or "").strip()
    return DYNASTY_ALIAS.get(v, v)


def _norm_category(v):
    v = (v or "").strip()
    return v if v in VALID_CATEGORIES else ""


def _chat_tools(messages, tools=None, max_tokens=200, stream=False):
    body = {"model": TOOL_MODEL, "messages": messages, "stream": stream,
            "options": {"temperature": 0.2, "num_predict": max_tokens}}
    if tools:
        body["tools"] = tools
    req = urllib.request.Request(OLLAMA, data=json.dumps(body).encode("utf-8"),
                                 headers={"Content-Type": "application/json"})
    if stream:
        return urllib.request.urlopen(req, timeout=180)
    return json.loads(urllib.request.urlopen(req, timeout=180).read().decode("utf-8"))


def _execute_tool(name, args):
    """执行工具，返回 (给模型看的结果, 文物列表, 归一化后的条件)"""
    args = args or {}
    try:
        if name == "search_relics":
            cond = {"dynasty": _norm_dynasty(args.get("dynasty")),
                    "category": _norm_category(args.get("category")),
                    "keyword": (args.get("keyword") or "").strip()}
            relics = _search_relics(cond)
            if len(relics) < 3:
                seen = {r.get("id") for r in relics}
                relics += [r for r in _semantic_relics(cond.get("keyword") or "") if r.get("id") not in seen]
            return {"count": len(relics), "relics": _context_items(relics)}, relics, cond

        if name == "get_relic_detail":
            cond = {"dynasty": "", "category": "", "keyword": (args.get("name") or "").strip()}
            relics = _search_relics(cond, size=3)
            return {"relics": _context_items(relics)}, relics, cond

        if name == "query_sites":
            sites = _search_sites(args.get("keyword"))
            relics = [i for s in sites for i in (s.get("items") or [])]
            return {"sites": [{"name": s["name"], "count": len(s.get("items") or [])} for s in sites],
                    "relics": _context_items(relics)}, relics, None

        if name == "semantic_search":
            q = (args.get("query") or "").strip()
            relics = _semantic_relics(q)
            return {"relics": _context_items(relics)}, relics, None
    except Exception as e:
        return {"error": str(e)[:80]}, [], None
    return {"error": "unknown tool"}, [], None


def _context_items(relics):
    """给模型看的精简文物信息（不带长文本，控 token）"""
    return [{"name": r.get("name"), "dynasty": r.get("dynastyName"), "category": r.get("categoryName"),
             "provenance": r.get("provenance"), "summary": r.get("summary")} for r in relics[:10]]


AGENT_PROMPT = ("你是洛阳博物馆的文物讲解助手。需要文物数据时调用工具；"
                "不需要数据（如打招呼）就直接回答。不要编造资料里没有的信息。")

ANSWER_HINT = ("请根据上面工具返回的结果，用 2-4 句话口语化地回答用户，"
               "只使用结果里的信息，不要编造，不要列编号，不要用 Markdown。")

'''
    marker = "# ---------- RAG 语义检索 ----------"
    assert marker in s
    s = s.replace(marker, block + marker, 1)
    open(p, "w", encoding="utf-8", newline="").write(s)
    print("Function Calling 基础模块已加入")