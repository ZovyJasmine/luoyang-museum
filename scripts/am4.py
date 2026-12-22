# 1) api
p = r"D:\毕业设计\frontend\src\api\index.js"
s = open(p, encoding="utf-8").read()
if "agentHistory" not in s:
    s = s + chr(10) + "export const agentHistory = (sessionKey) => http.get('/agent/history', { params: { sessionKey } })" + chr(10)
    open(p, "w", encoding="utf-8", newline="").write(s)
    print("api 已加 agentHistory")

# 2) AgentChat
p = r"D:\毕业设计\frontend\src\components\AgentChat.vue"
s = open(p, encoding="utf-8").read()
s = s.replace("import { agentChat } from '@/api'", "import { agentChat, agentHistory } from '@/api'", 1)

if "loadHistory" not in s:
    block = ("async function loadHistory() {" + chr(10) +
             "  try {" + chr(10) +
             "    const list = await agentHistory(sessionKey())" + chr(10) +
             "    if (list && list.length) {" + chr(10) +
             "      messages.value = list.map(m => ({ role: m.role, content: m.content, relics: [] }))" + chr(10) +
             "      scrollBottom()" + chr(10) +
             "    }" + chr(10) +
             "  } catch (e) {" + chr(10) +
             "    // 历史加载失败不影响新对话" + chr(10) +
             "  }" + chr(10) +
             "}" + chr(10) + chr(10))
    marker = "onMounted(() => {"
    assert marker in s
    s = s.replace(marker, block + marker, 1)
    s = s.replace("  if (p.get(\"chat\") === \"1\") {", "  loadHistory()" + chr(10) + "  if (p.get(\"chat\") === \"1\") {", 1)
    open(p, "w", encoding="utf-8", newline="").write(s)
    print("AgentChat 已加载历史")