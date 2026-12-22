p = r"D:\毕业设计\frontend\src\components\AgentChat.vue"
s = open(p, encoding="utf-8").read()
NL = chr(10)

# 1) 去掉候选提示模板
start = s.find('        <div v-if="voiceCandidates.length" class="voice-tip">')
if start >= 0:
    end = s.index('        <footer class="foot">', start)
    s = s[:start] + s[end:]
    print("候选提示模板已移除")

# 2) transcribe 简化：只填框
old = """async function transcribe(blob) {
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
"""
new = """async function transcribe(blob) {
  recognizing.value = true
  const tip = ElMessage({ message: "正在识别…", duration: 0 })
  try {
    const file = new File([blob], "voice.webm", { type: "audio/webm" })
    const data = await asrRecognize(file)
    tip.close()
    const text = (data.text || "").trim()
    if (!text) {
      ElMessage.warning("没有听清，请再说一次")
      return
    }
    input.value = text
    ElMessage.success("已填入输入框，可直接修改后发送")
  } catch (e) {
    tip.close()
    ElMessage.error(e.message || "识别失败")
  } finally {
    recognizing.value = false
  }
}
"""
assert old in s
s = s.replace(old, new, 1)

# 3) 清理不用的状态与样式
s = s.replace('const voiceCandidates = ref([])' + NL, '', 1)
s = s.replace('import { agentChat, agentHistory, asrRecognize, nameSuggest } from \'@/api\'',
              'import { agentChat, agentHistory, asrRecognize } from \'@/api\'', 1)
open(p, "w", encoding="utf-8", newline="").write(s)
print("前端已简化为纯转写")