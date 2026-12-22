<template>
  <div class="agent">
    <transition name="pop">
      <div v-if="open" class="panel">
        <header class="head">
          <div class="title">
            <span class="avatar">洛</span>
            <div>
              <b>洛博小助手</b>
              <small>文物导览 · 本地模型</small>
            </div>
          </div>
          <el-icon class="close" @click="open = false"><Close /></el-icon>
        </header>

        <div ref="listEl" class="body">
          <div class="msg bot">
            <div class="bubble">
              您好，我是洛阳博物馆的讲解员助手。可以问我「唐代有哪些唐三彩」「偃师出土了哪些文物」这类问题。
            </div>
          </div>

          <div v-for="(m, i) in messages" :key="i" class="msg" :class="m.role">
            <div class="bubble">
              <div v-if="m.role === 'assistant' && !m.content" class="typing"><i></i><i></i><i></i></div>
              <div v-else class="text">{{ m.content }}</div>
              <div v-if="m.relics && m.relics.length" class="relics">
                <router-link
                  v-for="r in m.relics"
                  :key="r.id"
                  :to="`/relics/${r.id}`"
                  class="relic"
                  @click="open = false"
                >
                  <img :src="r.coverUrl || '/uploads/placeholder.svg'" :alt="r.name" />
                  <span>{{ r.name }}</span>
                </router-link>
              </div>
            </div>
          </div>

          <div v-if="!messages.length" class="suggest">
            <span v-for="q in suggestions" :key="q" @click="ask(q)">{{ q }}</span>
          </div>
        </div>

        <footer class="foot">
          <el-button
            class="mic"
            :type="listening ? 'danger' : 'default'"
            circle
            :title="listening ? '正在听…点击停止' : '语音提问'"
            @click="toggleVoice"
          >
            <el-icon><Microphone /></el-icon>
          </el-button>
          <el-input
            v-model="input"
            placeholder="问点什么…"
            :disabled="loading"
            @keyup.enter="send"
          />
          <el-button type="primary" :disabled="!input.trim() || loading" @click="send">
            <el-icon><Promotion /></el-icon>
          </el-button>
        </footer>
      </div>
    </transition>

    <button v-if="!open" class="fab" @click="open = true">
      <span>问</span>
    </button>
  </div>
</template>

<script setup>
import { nextTick, onMounted, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { agentChat, agentHistory, asrRecognize } from '@/api'
// 会话 key 需要区分登录用户，必须引入用户 store（之前遗漏，导致发送提问时抛 ReferenceError）
import { userStore } from '@/stores/user'

const open = ref(false)
const input = ref('')
const loading = ref(false)
const messages = ref([])
const listEl = ref(null)
const listening = ref(false)
const recognizing = ref(false)
let mediaRecorder = null
let audioChunks = []
let recognition = null

const suggestions = [
  '唐代有哪些唐三彩？',
  '偃师出土了哪些文物？',
  '母鼓铜方罍是什么年代的？',
  '有哪些一级文物？'
]

function sessionKey() {
  // 登录用户固定用 u{id}，换浏览器、清缓存都能接上同一份历史
  if (userStore.token && userStore.id) return "u" + userStore.id
  let k = localStorage.getItem('agent_session')
  if (!k) {
    k = (crypto.randomUUID ? crypto.randomUUID() : 's-' + Date.now() + '-' + Math.random().toString(36).slice(2))
    localStorage.setItem('agent_session', k)
  }
  return k
}

async function scrollBottom() {
  await nextTick()
  if (listEl.value) listEl.value.scrollTop = listEl.value.scrollHeight
}

async function ask(q) {
  const question = (q || input.value).trim()
  if (!question || loading.value) return
  input.value = ""
  messages.value.push({ role: "user", content: question })
  messages.value.push({ role: "assistant", content: "", relics: [] })
  // 必须从数组里取回响应式代理；直接修改原始对象不会触发视图更新
  const bot = messages.value[messages.value.length - 1]
  loading.value = true
  scrollBottom()

  let closed = false
  const finish = () => {
    if (closed) return
    closed = true
    loading.value = false
    scrollBottom()
  }

  // 任何前端异常都不能让界面卡在「...」状态，否则后续提问会被 loading 挡住
  try {
    startStream(question, bot, finish)
  } catch (e) {
    bot.content = "抱歉，页面出现异常，请刷新后重试。"
    console.error("智能体请求失败", e)
    finish()
  }
}

function startStream(question, bot, finish) {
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

async function loadHistory() {
  try {
    const list = await agentHistory(sessionKey())
    if (list && list.length) {
      messages.value = list.map(m => ({ role: m.role, content: m.content, relics: [] }))
      scrollBottom()
    }
  } catch (e) {
    // 历史加载失败不影响新对话
  }
}

onMounted(() => {
  const p = new URLSearchParams(location.search)
  loadHistory()
  if (p.get("chat") === "1") {
    open.value = true
    const q = p.get("q")
    if (q) setTimeout(() => ask(q), 300)
  }
})

async function toggleVoice() {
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

function send() {
  if (loading.value) return
  ask()
}
</script>

<style scoped>
.agent { position: fixed; right: 24px; bottom: 24px; z-index: 900; }

.fab {
  width: 58px; height: 58px; border-radius: 50%; border: none; cursor: pointer;
  background: linear-gradient(145deg, #8f1d1d, #6d1616); color: #fff;
  box-shadow: 0 10px 24px rgba(120, 30, 30, .35);
  font-family: "Songti SC", serif; font-size: 24px;
  transition: transform .18s;
}
.fab:hover { transform: scale(1.06); }

.panel {
  width: 380px; height: 560px; display: flex; flex-direction: column;
  background: #fff; border-radius: 14px; overflow: hidden;
  box-shadow: 0 18px 46px rgba(70, 40, 20, .24);
}
.head {
  background: linear-gradient(135deg, #8f1d1d, #6d1616); color: #fff;
  padding: 12px 14px; display: flex; align-items: center; justify-content: space-between;
}
.title { display: flex; align-items: center; gap: 10px; }
.avatar {
  width: 34px; height: 34px; border-radius: 50%; background: #fff; color: #8f1d1d;
  display: flex; align-items: center; justify-content: center;
  font-family: "Songti SC", serif; font-size: 17px;
}
.title b { display: block; font-size: 14.5px; letter-spacing: 1px; }
.title small { font-size: 11px; opacity: .75; }
.close { cursor: pointer; opacity: .85; }
.close:hover { opacity: 1; }

.body { flex: 1; overflow: auto; padding: 14px; background: #faf7f1; }
.msg { display: flex; margin-bottom: 12px; }
.msg.user { justify-content: flex-end; }
.bubble {
  max-width: 84%; padding: 10px 13px; border-radius: 12px;
  font-size: 13.5px; line-height: 1.75; background: #fff;
  box-shadow: 0 1px 4px rgba(0,0,0,.06); color: #333;
}
.msg.user .bubble { background: #8f1d1d; color: #fff; }
.text { white-space: pre-wrap; }

.relics { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 10px; }
.relic {
  display: flex; align-items: center; gap: 6px; padding: 4px 8px 4px 4px;
  background: #f7f1e6; border-radius: 8px; font-size: 12px; color: #6b5a3c;
}
.relic:hover { background: #f0e5d2; }
.relic img { width: 28px; height: 28px; object-fit: contain; background: #fff; border-radius: 5px; }

.typing { display: flex; gap: 4px; padding: 14px 16px; }
.typing i {
  width: 6px; height: 6px; border-radius: 50%; background: #c9b9a2;
  animation: bounce 1.2s infinite;
}
.typing i:nth-child(2) { animation-delay: .15s; }
.typing i:nth-child(3) { animation-delay: .3s; }
@keyframes bounce { 0%,60%,100%{transform:translateY(0);opacity:.5} 30%{transform:translateY(-4px);opacity:1} }

.suggest { display: flex; flex-direction: column; gap: 8px; margin-top: 6px; }
.suggest span {
  font-size: 12.5px; color: #8a6a3a; background: #fff; border: 1px dashed #e2d6c2;
  padding: 8px 12px; border-radius: 9px; cursor: pointer;
}
.suggest span:hover { background: #fdf7ee; border-color: #c9a86a; }

.foot { display: flex; gap: 8px; padding: 10px 12px; border-top: 1px solid #eee7db; background: #fff; }
.foot :deep(.el-button) { padding: 8px 12px; }
.mic { flex: none; }
.voice-tip { padding: 8px 14px; font-size: 12.5px; color: #8a6a3a; background: #faf5ea;
  border-top: 1px solid #efe6d6; display: flex; flex-wrap: wrap; gap: 8px; align-items: center; }
.voice-tip a { color: var(--ly-red); cursor: pointer; text-decoration: underline; }

.pop-enter-active, .pop-leave-active { transition: .18s ease; }
.pop-enter-from, .pop-leave-to { opacity: 0; transform: translateY(10px) scale(.98); }

@media (max-width: 480px) {
  .agent { right: 14px; bottom: 14px; }
  .panel { width: calc(100vw - 28px); height: 68vh; }
}
</style>
