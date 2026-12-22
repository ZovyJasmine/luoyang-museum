p = r"D:\毕业设计\frontend\src\components\AgentChat.vue"
s = open(p, encoding="utf-8").read()
i = s.index("async function ask(q) {")
j = s.index("function send() {")
new = '''async function ask(q) {
  const question = (q || input.value).trim()
  if (!question || loading.value) return
  input.value = ""
  messages.value.push({ role: "user", content: question })
  const bot = { role: "assistant", content: "", relics: [] }
  messages.value.push(bot)
  loading.value = true
  scrollBottom()

  let closed = false
  const finish = () => {
    if (closed) return
    closed = true
    loading.value = false
    scrollBottom()
  }

  const url = "/api/agent/chat/stream?question=" + encodeURIComponent(question) +
              "&sessionKey=" + encodeURIComponent(sessionKey())
  const es = new EventSource(url)

  es.onmessage = (e) => {
    let d
    try { d = JSON.parse(e.data) } catch { return }
    if (d.type === "delta") {
      bot.content += d.text
      scrollBottom()
    } else if (d.type === "relics") {
      bot.relics = d.items || []
    } else if (d.type === "error") {
      bot.content = bot.content || ("抱歉，" + (d.message || "出了点问题"))
      es.close(); finish()
    } else if (d.type === "done") {
      es.close(); finish()
    }
  }

  es.onerror = () => {
    es.close()
    if (!bot.content) bot.content = "抱歉，智能体暂时无法回答，请稍后再试。"
    finish()
  }
}

'''
s = s[:i] + new + s[j:]
open(p, "w", encoding="utf-8", newline="").write(s)
print("ask 已改为 EventSource 流式")