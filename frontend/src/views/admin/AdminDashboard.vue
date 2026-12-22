<template>
  <div v-loading="loading" class="dash">
    <!-- 数字卡片 -->
    <div class="cards">
      <div class="stat card">
        <div class="label">在展文物</div>
        <div class="num">{{ data.totalRelics ?? '-' }}</div>
        <div class="hint">件</div>
      </div>
      <div class="stat card">
        <div class="label">注册用户</div>
        <div class="num">{{ data.totalUsers ?? '-' }}</div>
        <div class="hint">人</div>
      </div>
      <div class="stat card">
        <div class="label">收藏总数</div>
        <div class="num">{{ data.totalFavorites ?? '-' }}</div>
        <div class="hint">次</div>
      </div>
      <div class="stat card">
        <div class="label">累计浏览</div>
        <div class="num">{{ data.totalViews ?? '-' }}</div>
        <div class="hint">次</div>
      </div>
    </div>

    <!-- 第一行图表 -->
    <div class="row">
      <div class="panel card">
        <h3>文物浏览量 Top 10</h3>
        <div ref="topRef" class="chart"></div>
      </div>
      <div class="panel card">
        <h3>文物分类分布</h3>
        <div ref="catRef" class="chart"></div>
      </div>
    </div>

    <!-- 第二行图表 -->
    <div class="row">
      <div class="panel card">
        <h3>出土地分布 Top 10</h3>
        <div ref="siteRef" class="chart"></div>
      </div>
      <div class="panel card">
        <h3>近 7 天访问趋势</h3>
        <div ref="trendRef" class="chart"></div>
      </div>
    </div>
  </div>
</template>
<script setup>
import { nextTick, onBeforeUnmount, onMounted, reactive, ref } from 'vue'
import * as echarts from 'echarts'
import { ElMessage } from 'element-plus'
import { http } from '@/api/http'

const loading = ref(true)
const data = reactive({
  totalRelics: null, totalUsers: null, totalFavorites: null, totalViews: null,
  topRelics: [], categoryDist: [], siteDist: [], visitTrend: []
})

const topRef = ref(null)
const catRef = ref(null)
const siteRef = ref(null)
const trendRef = ref(null)
let charts = []

const RED = '#7a1c1c'
const GOLD = '#b8912f'
const PALETTE = ['#7a1c1c', '#a8483a', '#c97b5a', '#d9a95e', '#8a9a5b', '#5f7f8f']

function makeChart(el, option) {
  const c = echarts.init(el)
  c.setOption(option)
  charts.push(c)
  return c
}

function barOption(names, values, color) {
  return {
    grid: { left: 10, right: 30, top: 10, bottom: 10, containLabel: true },
    tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
    xAxis: { type: 'value', splitLine: { lineStyle: { color: '#f0ebe0' } }, axisLabel: { color: '#8a8378' } },
    yAxis: {
      type: 'category', inverse: true,
      data: names,
      axisLine: { show: false }, axisTick: { show: false },
      axisLabel: { color: '#5f574c', width: 110, overflow: 'truncate' }
    },
    series: [{
      type: 'bar', data: values, barWidth: '55%',
      itemStyle: { color, borderRadius: [0, 4, 4, 0] },
      label: { show: true, position: 'right', color: '#8a8378', fontSize: 11 }
    }]
  }
}

function renderCharts() {
  if (data.topRelics.length) {
    makeChart(topRef.value, barOption(
      data.topRelics.map(x => x.name), data.topRelics.map(x => x.value), RED))
  }
  if (data.categoryDist.length) {
    makeChart(catRef.value, {
      tooltip: { trigger: 'item', formatter: '{b}: {c} 件 ({d}%)' },
      legend: { bottom: 0, textStyle: { color: '#5f574c', fontSize: 12 } },
      color: PALETTE,
      series: [{
        type: 'pie', radius: ['42%', '66%'], center: ['50%', '45%'],
        avoidLabelOverlap: true,
        itemStyle: { borderColor: '#fff', borderWidth: 2 },
        label: { show: false },
        data: data.categoryDist.map(x => ({ name: x.name, value: x.value }))
      }]
    })
  }
  if (data.siteDist.length) {
    makeChart(siteRef.value, barOption(
      data.siteDist.map(x => x.name), data.siteDist.map(x => x.value), GOLD))
  }
  makeChart(trendRef.value, {
    grid: { left: 10, right: 20, top: 20, bottom: 10, containLabel: true },
    tooltip: { trigger: 'axis' },
    xAxis: { type: 'category', data: data.visitTrend.map(x => x.name), axisLabel: { color: '#8a8378' } },
    yAxis: { type: 'value', minInterval: 1, splitLine: { lineStyle: { color: '#f0ebe0' } }, axisLabel: { color: '#8a8378' } },
    series: [{
      type: 'line', smooth: true, symbolSize: 7,
      data: data.visitTrend.map(x => x.value),
      lineStyle: { color: RED, width: 2.5 },
      itemStyle: { color: RED },
      areaStyle: {
        color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
          { offset: 0, color: 'rgba(122,28,28,.22)' },
          { offset: 1, color: 'rgba(122,28,28,0)' }
        ])
      }
    }]
  })
}

async function load() {
  loading.value = true
  try {
    const d = await http.get('/admin/stats/dashboard')
    Object.assign(data, d)
    await nextTick()
    renderCharts()
  } catch (e) {
    ElMessage.error(e.message || '加载失败')
  } finally {
    loading.value = false
  }
}

function onResize() {
  charts.forEach(c => c.resize())
}

onMounted(() => {
  load()
  window.addEventListener('resize', onResize)
})

onBeforeUnmount(() => {
  window.removeEventListener('resize', onResize)
  charts.forEach(c => c.dispose())
  charts = []
})
</script>

<style scoped>
.dash { display: flex; flex-direction: column; gap: 16px; }
.cards { display: grid; grid-template-columns: repeat(4, 1fr); gap: 16px; }
.stat { padding: 18px 20px; }
.stat .label { font-size: 13px; color: var(--ly-muted); }
.stat .num { font-family: "Songti SC", serif; font-size: 30px; color: var(--ly-red); line-height: 1.3; margin-top: 4px; }
.stat .hint { font-size: 12px; color: #b0a795; }
.row { display: grid; grid-template-columns: 1.15fr 1fr; gap: 16px; }
.panel { padding: 16px 18px 10px; }
.panel h3 { margin: 0 0 6px; font-size: 14px; color: #3a3a3a; letter-spacing: 1px; }
.chart { width: 100%; height: 300px; }
@media (max-width: 1200px) {
  .cards { grid-template-columns: repeat(2, 1fr); }
  .row { grid-template-columns: 1fr; }
}
</style>
