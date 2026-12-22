# -*- coding: utf-8 -*-
import os
R = r"D:\毕业设计\frontend"

# 1) API 增加
p = os.path.join(R, r"src\api\index.js")
s = open(p, encoding="utf-8").read()
if "agentChat" not in s:
    s += """
/* ---------- 智能体 ---------- */
export const agentChat = (question, sessionKey) =>
  http.post('/agent/chat', { question, sessionKey }, { timeout: 120000 })
"""
    open(p, "w", encoding="utf-8", newline="").write(s)
    print("API 已加 agentChat")

# 2) App.vue 引入
p = os.path.join(R, r"src\App.vue")
s = open(p, encoding="utf-8").read()
if "AgentChat" not in s:
    s = s.replace("import SiteFooter from '@/components/SiteFooter.vue'",
                  "import SiteFooter from '@/components/SiteFooter.vue'\nimport AgentChat from '@/components/AgentChat.vue'")
    s = s.replace("    <SiteFooter v-if=\"!isAdmin\" />",
                  "    <SiteFooter v-if=\"!isAdmin\" />\n    <AgentChat v-if=\"!isAdmin\" />")
    open(p, "w", encoding="utf-8", newline="").write(s)
    print("App.vue 已引入 AgentChat")

# 3) 聊天窗组件
comp = r"""<template>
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
              <div class="text">{{ m.content }}</div>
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

          <div v-if="loading" class="msg bot">
            <div class="bubble typing"><i></i><i></i><i></i></div>
          </div>

          <div v-if="!messages.length" class="suggest">
            <span v-for="q in suggestions" :key="q" @click="ask(q)">{{ q }}</span>
          </div>
        </div>

        <footer class="foot">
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
import { nextTick, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { agentChat } from '@/api'

const open = ref(false)
const input = ref('')
const loading = ref(false)
const messages = ref([])
const listEl = ref(null)

const suggestions = [
  '唐代有哪些唐三彩？',
  '偃师出土了哪些文物？',
  '母鼓铜方罍是什么年代的？',
  '有哪些一级文物？'
]

function sessionKey() {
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
  input.value = ''
  messages.value.push({ role: 'user', content: question })
  loading.value = true
  scrollBottom()
  try {
    const data = await agentChat(question, sessionKey())
    messages.value.push({
      role: 'assistant',
      content: data.answer,
      relics: data.relics || []
    })
  } catch (e) {
    messages.value.push({
      role: 'assistant',
      content: '抱歉，' + (e.message || '我暂时回答不了这个问题') + '。'
    })
  } finally {
    loading.value = false
    scrollBottom()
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

.pop-enter-active, .pop-leave-active { transition: .18s ease; }
.pop-enter-from, .pop-leave-to { opacity: 0; transform: translateY(10px) scale(.98); }

@media (max-width: 480px) {
  .agent { right: 14px; bottom: 14px; }
  .panel { width: calc(100vw - 28px); height: 68vh; }
}
</style>
"""
open(os.path.join(R, r"src\components\AgentChat.vue"), "w", encoding="utf-8", newline="").write(comp)
print("AgentChat.vue 已生成")