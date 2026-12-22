p = r"D:\毕业设计\frontend\src\components\AgentChat.vue"
s = open(p, encoding="utf-8").read()
s = s.replace("import { nextTick, ref } from 'vue'", "import { nextTick, onMounted, ref } from 'vue'")
s = s.replace("function send() {", """onMounted(() => {
  // 支持 ?chat=1 自动打开面板，?q=问题 自动提问（便于演示和截图）
  const p = new URLSearchParams(location.search)
  if (p.get('chat') === '1') {
    open.value = true
    const q = p.get('q')
    if (q) setTimeout(() => ask(q), 300)
  }
})

function send() {""")
open(p, "w", encoding="utf-8", newline="").write(s)
print("已支持 ?chat=1 自动打开")