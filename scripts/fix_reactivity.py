p = r"D:\毕业设计\frontend\src\components\AgentChat.vue"
s = open(p, encoding="utf-8").read()
old = '''  const bot = { role: "assistant", content: "", relics: [] }
  messages.value.push(bot)'''
new = '''  messages.value.push({ role: "assistant", content: "", relics: [] })
  // 必须从数组里取回响应式代理；直接修改原始对象不会触发视图更新
  const bot = messages.value[messages.value.length - 1]'''
assert old in s, "未找到 push 片段"
s = s.replace(old, new, 1)
open(p, "w", encoding="utf-8", newline="").write(s)
print("已改用响应式代理对象")