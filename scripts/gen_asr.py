p = r"D:\毕业设计\frontend\src\components\AgentChat.vue"
s = open(p, encoding="utf-8").read()
NL = chr(10)

# 模板：footer 加麦克风
old = """        <footer class="foot">
          <el-input"""
new = """        <footer class="foot">
          <el-button
            class="mic"
            :type="listening ? 'danger' : 'default'"
            circle
            :title="listening ? '正在听…点击停止' : '语音提问'"
            @click="toggleVoice"
          >
            <el-icon><Microphone /></el-icon>
          </el-button>
          <el-input"""
assert old in s
s = s.replace(old, new, 1)

# 状态
s = s.replace("const listEl = ref(null)", "const listEl = ref(null)" + NL + "const listening = ref(false)" + NL + "let recognition = null", 1)

# 方法
if "toggleVoice" not in s.split("function send()")[0]:
    method = ("function toggleVoice() {" + NL +
              "  const SR = window.SpeechRecognition || window.webkitSpeechRecognition" + NL +
              "  if (!SR) {" + NL +
              "    ElMessage.warning('当前浏览器不支持语音识别，请使用 Chrome 或 Edge')" + NL +
              "    return" + NL +
              "  }" + NL +
              "  if (listening.value) {" + NL +
              "    if (recognition) recognition.stop()" + NL +
              "    return" + NL +
              "  }" + NL +
              "  recognition = new SR()" + NL +
              "  recognition.lang = 'zh-CN'" + NL +
              "  recognition.interimResults = false" + NL +
              "  recognition.maxAlternatives = 1" + NL +
              "  recognition.onresult = (e) => {" + NL +
              "    const text = e.results[0][0].transcript" + NL +
              "    input.value = text" + NL +
              "    ElMessage.success('已识别：' + text)" + NL +
              "  }" + NL +
              "  recognition.onerror = (e) => {" + NL +
              "    listening.value = false" + NL +
              "    if (e.error === 'not-allowed') ElMessage.error('麦克风权限被拒绝')" + NL +
              "    else if (e.error === 'network') ElMessage.error('语音服务需要联网，当前网络不可用')" + NL +
              "    else ElMessage.error('语音识别失败：' + e.error)" + NL +
              "  }" + NL +
              "  recognition.onend = () => { listening.value = false }" + NL +
              "  try {" + NL +
              "    recognition.start()" + NL +
              "    listening.value = true" + NL +
              "  } catch (e) {" + NL +
              "    listening.value = false" + NL +
              "  }" + NL +
              "}" + NL + NL)
    marker = "function send() {"
    s = s.replace(marker, method + marker, 1)

# 样式
s = s.replace(".foot :deep(.el-button) { padding: 8px 12px; }",
              ".foot :deep(.el-button) { padding: 8px 12px; }" + NL +
              ".mic { flex: none; }", 1)

open(p, "w", encoding="utf-8", newline="").write(s)
print("语音提问已加入")