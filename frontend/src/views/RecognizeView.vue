<template>
  <div class="container rec-page">
    <h1 class="section-title">拍照识别</h1>
    <div class="section-sub">上传或拍摄一件文物，系统用图像特征比对给出最相似的 5 件馆藏</div>

    <div class="panel card">
      <div
        class="drop"
        :class="{ over: dragging }"
        @click="pick"
        @dragover.prevent="dragging = true"
        @dragleave="dragging = false"
        @drop.prevent="onDrop"
      >
        <img v-if="preview" :src="preview" alt="预览" />
        <template v-else>
          <div class="drop-ico"><el-icon :size="34"><Picture /></el-icon></div>
          <div class="drop-main">点击选择图片，或拖拽到这里</div>
          <div class="drop-sub">支持 jpg / png，单张不超过 10MB</div>
        </template>
      </div>
      <input ref="fileEl" type="file" accept="image/*" hidden @change="onPick" />

      <div class="ops">
        <el-button :type="camOn ? 'danger' : 'default'" @click="toggleCam">
          <el-icon><Camera /></el-icon> {{ camOn ? '关闭摄像头' : '用摄像头拍照' }}
        </el-button>
        <el-button v-if="camOn" type="primary" @click="shoot">拍下这张</el-button>
        <el-button type="primary" :disabled="!file" :loading="busy" @click="run">开始识别</el-button>
        <el-button v-if="preview" @click="reset">重新选择</el-button>
      </div>

      <video v-show="camOn" ref="videoEl" autoplay playsinline class="video"></video>
    </div>

    <div v-if="results.length" class="results">
      <h2 class="section-title">识别结果</h2>
      <div class="section-sub">最相似的一件，以及另外四件相近馆藏，点击可查看详情</div>

      <router-link v-if="results[0]" :to="`/relics/${results[0].id}`" class="best card">
        <div class="best-img">
          <img :src="results[0].coverUrl || '/uploads/placeholder.svg'" :alt="results[0].name" />
        </div>
        <span class="badge">最相似</span>
        <h3>{{ results[0].name }}</h3>
        <span class="more">查看详情 →</span>
      </router-link>

      <div v-if="results.length > 1" class="others">
        <router-link
          v-for="r in results.slice(1, 5)"
          :key="r.id"
          :to="`/relics/${r.id}`"
          class="other card"
        >
          <img :src="r.coverUrl || '/uploads/placeholder.svg'" :alt="r.name" />
          <b>{{ r.name }}</b>
        </router-link>
      </div>
    </div>
  </div>
</template>

<script setup>
import { onBeforeUnmount, onMounted, ref } from 'vue'
import { useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import { recognize } from '@/api'

const fileEl = ref(null)
const videoEl = ref(null)
const file = ref(null)
const preview = ref('')
const results = ref([])
const busy = ref(false)
const dragging = ref(false)
const camOn = ref(false)

let stream = null

function pick() { fileEl.value?.click() }

function setFile(f) {
  if (!f) return
  if (!f.type.startsWith('image/')) return ElMessage.warning('请选择图片文件')
  if (f.size > 10 * 1024 * 1024) return ElMessage.warning('图片不能超过 10MB')
  file.value = f
  preview.value = URL.createObjectURL(f)
  results.value = []
}

function onPick(e) { setFile(e.target.files[0]) }

function onDrop(e) { dragging.value = false; setFile(e.dataTransfer.files[0]) }

async function run() {
  if (!file.value) return
  busy.value = true
  try {
    results.value = await recognize(file.value)
    ElMessage.success('识别完成')
  } catch (e) {
    ElMessage.error(e.message || '识别失败')
  } finally {
    busy.value = false
  }
}

async function toggleCam() {
  if (camOn.value) return stopCam()
  try {
    stream = await navigator.mediaDevices.getUserMedia({ video: { facingMode: 'environment' } })
    camOn.value = true
  } catch (e) {
    ElMessage.error('无法打开摄像头：' + e.message)
  }
}

function shoot() {
  const v = videoEl.value
  if (!v || !v.videoWidth) return
  const c = document.createElement('canvas')
  c.width = v.videoWidth
  c.height = v.videoHeight
  c.getContext('2d').drawImage(v, 0, 0)
  c.toBlob((b) => {
    setFile(new File([b], 'camera.jpg', { type: 'image/jpeg' }))
    stopCam()
  }, 'image/jpeg', 0.92)
}

function stopCam() {
  if (stream) { stream.getTracks().forEach(t => t.stop()); stream = null }
  camOn.value = false
}

function reset() {
  file.value = null
  preview.value = ''
  results.value = []
  if (fileEl.value) fileEl.value.value = ''
}

const route = useRoute()

// 演示用：?demo=1 时自动用一张馆藏图跑一次识别（便于答辩和截图）
onMounted(async () => {
  if (route.query.demo !== "1") return
  try {
    const res = await fetch("/uploads/2-母鼓铜方罍.png")
    const blob = await res.blob()
    setFile(new File([blob], "demo.png", { type: "image/png" }))
    setTimeout(run, 400)
  } catch (e) {
    ElMessage.error("演示图片加载失败")
  }
})

onBeforeUnmount(stopCam)
</script>

<style scoped>
.rec-page { padding-top: 30px; }
.panel { padding: 18px; margin-top: 8px; }
.drop {
  border: 2px dashed #d8cdb9; border-radius: 12px; background: #fffdf8;
  min-height: 260px; display: flex; flex-direction: column; align-items: center; justify-content: center;
  cursor: pointer; transition: .18s; padding: 18px;
}
.drop:hover, .drop.over { border-color: var(--ly-red); background: #fdf7ee; }
.drop img { max-width: 100%; max-height: 340px; border-radius: 8px; }
.drop-ico { color: #c9b48c; margin-bottom: 10px; }
.drop-main { font-size: 15px; color: #5b5348; margin-bottom: 6px; }
.drop-sub { font-size: 12px; color: var(--ly-muted); }
.ops { display: flex; gap: 10px; margin-top: 14px; flex-wrap: wrap; }
.video { width: 100%; max-height: 380px; margin-top: 14px; border-radius: 10px; background: #000; }
.results { margin-top: 30px; }

.best {
  display: flex; flex-direction: column; align-items: center;
  padding: 22px 20px 24px; margin-top: 10px; transition: transform .2s, box-shadow .2s;
}
.best:hover { transform: translateY(-3px); box-shadow: 0 10px 26px rgba(80, 40, 20, .12); }
.best-img {
  width: 100%; display: flex; justify-content: center; align-items: center;
  background: #f7f2e8; border-radius: 10px; padding: 20px;
}
.best-img img { max-height: 340px; max-width: 100%; object-fit: contain; }
.badge {
  margin-top: 16px; font-size: 11px; color: #fff; background: var(--ly-red);
  padding: 2px 12px; border-radius: 10px; letter-spacing: 1px;
}
.best h3 {
  font-family: "Songti SC", "SimSun", serif; font-size: 24px;
  margin: 10px 0 6px; letter-spacing: 2px; color: #3a2a22;
}
.more { font-size: 13px; color: var(--ly-red); }

.others {
  display: grid; grid-template-columns: repeat(4, 1fr); gap: 14px; margin-top: 16px;
}
.other {
  padding: 12px 12px 14px; display: flex; flex-direction: column;
  align-items: center; gap: 8px; transition: transform .18s, box-shadow .18s;
}
.other:hover { transform: translateY(-3px); box-shadow: 0 8px 20px rgba(80, 40, 20, .1); }
.other img {
  width: 100%; height: 120px; object-fit: contain;
  background: #f7f2e8; border-radius: 8px;
}
.other b { font-size: 13px; text-align: center; color: #3a3a3a; font-weight: 600; }

@media (max-width: 768px) {
  .others { grid-template-columns: repeat(2, 1fr); }
  .best-img img { max-height: 240px; }
}
</style>
