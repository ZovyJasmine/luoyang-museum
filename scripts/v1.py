p = r"D:\毕业设计\frontend\src\components\AgentChat.vue"
s = open(p, encoding="utf-8").read()
a = '          <div v-if="loading" class="msg bot">'
i = s.find(a)
if i >= 0:
    j = s.find('</div>', s.find('typing', i)) 
    k = s.find('</div>', j + 6)
    s = s[:i] + s[k + 6:].lstrip(chr(10))
    print("已移除独立 typing 块")
old = '<div class="text">{{ m.content }}</div>'
new = '<div v-if="m.role === \'assistant\' && !m.content" class="typing"><i></i><i></i><i></i></div>' + chr(10) + '              <div v-else class="text">{{ m.content }}</div>'
if old in s:
    s = s.replace(old, new, 1)
    print("已改为空内容时显示打字动画")
open(p, "w", encoding="utf-8", newline="").write(s)