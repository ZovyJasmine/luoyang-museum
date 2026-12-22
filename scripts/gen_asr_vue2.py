p = r"D:\毕业设计\frontend\src\components\AgentChat.vue"
s = open(p, encoding="utf-8").read()
NL = chr(10)

# 1) 模板候选提示
if "voice-tip" not in s:
    s = s.replace('        <footer class="foot">',
                  '        <div v-if="voiceCandidates.length" class="voice-tip">' + NL +
                  '          <span>你是不是想问：</span>' + NL +
                  '          <a v-for="c in voiceCandidates" :key="c.name" @click="applyCandidate(c)">{{ c.corrected }}</a>' + NL +
                  '        </div>' + NL + NL +
                  '        <footer class="foot">', 1)
    print("模板已加候选提示")

# 2) import
s = s.replace("import { agentChat, agentHistory } from '@/api'",
              "import { agentChat, agentHistory, asrRecognize, nameSuggest } from '@/api'", 1)

# 3) 状态
if "recognizing" not in s:
    s = s.replace("const listening = ref(false)",
                  "const listening = ref(false)" + NL +
                  "const recognizing = ref(false)" + NL +
                  "const voiceCandidates = ref([])" + NL +
                  "let mediaRecorder = null" + NL +
                  "let audioChunks = []", 1)
    print("状态已加")

# 4) 函数：插在 function send() 前
if "async function toggleVoice" not in s:
    fn = '''async function toggleVoice() {
  if (listening.value) {
    if (mediaRecorder && mediaRecorder.state !== "inactive") mediaRecorder.stop()
    return
  }
  if (!navigator.mediaDevices || !window.MediaRecorder) {
    ElMessage.warning("当前浏览器不支持录音，请使用 Chrome 或 Edge")
    return
  }
  try {
    const stream = await navigator.mediaDevices.getUserMedia({ audio: true })
    mediaRecorder = new MediaRecorder(stream, { mimeType: "audio/webm" })
    audioChunks = []
    mediaRecorder.ondataavailable = (e) => { if (e.data.size > 0) audioChunks.push(e.data) }
    mediaRecorder.onstop = async () => {
      stream.getTracks().forEach((t) => t.stop())
      listening.value = false
      const blob = new Blob(audioChunks, { type: "audio/webm" })
      if (blob.size < 1000) {
        ElMessage.warning("没有录到声音，请重试")
        return
      }
      await transcribe(blob)
    }
    mediaRecorder.start()
    listening.value = true
  } catch (e) {
    ElMessage.error("无法使用麦克风：" + e.message)
  }
}

async function transcribe(blob) {
  recognizing.value = true
  voiceCandidates.value = []
  const tip = ElMessage({ message: "正在识别…", duration: 0 })
  try {
    const file = new File([blob], "voice.webm", { type: "audio/webm" })
    const data = await asrRecognize(file)
    input.value = data.text || ""
    tip.close()
    if (input.value) {
      const cands = await nameSuggest(input.value).catch(() => [])
      voiceCandidates.value = cands || []
      ElMessage.success(voiceCandidates.value.length ? "识别完成，请确认下方候选" : "识别完成，请核对文字")
    }
  } catch (e) {
    tip.close()
    ElMessage.error(e.message || "识别失败")
  } finally {
    recognizing.value = false
  }
}

function applyCandidate(c) {
  input.value = c.corrected
  voiceCandidates.value = []
}

'''
    s = s.replace("function send() {", fn + "function send() {", 1)
    print("函数已插入")

# 5) 样式
if ".voice-tip" not in s:
    s = s.replace(".mic { flex: none; }",
                  ".mic { flex: none; }" + NL +
                  ".voice-tip { padding: 8px 14px; font-size: 12.5px; color: #8a6a3a; background: #faf5ea;" + NL +
                  "  border-top: 1px solid #efe6d6; display: flex; flex-wrap: wrap; gap: 8px; align-items: center; }" + NL +
                  ".voice-tip a { color: var(--ly-red); cursor: pointer; text-decoration: underline; }", 1)
    print("样式已加")

open(p, "w", encoding="utf-8", newline="").write(s)