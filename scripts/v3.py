p = r"D:\毕业设计\frontend\src\components\AgentChat.vue"
s = open(p, encoding="utf-8").read()
if "chat=1" not in s:
    block = '''onMounted(() => {
  const p = new URLSearchParams(location.search)
  if (p.get("chat") === "1") {
    open.value = true
    const q = p.get("q")
    if (q) setTimeout(() => ask(q), 300)
  }
})

'''
    s = s.replace("function send() {", block + "function send() {", 1)
    open(p, "w", encoding="utf-8", newline="").write(s)
    print("onMounted 已补回")
else:
    print("已存在")