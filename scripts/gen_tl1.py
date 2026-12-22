p = r"D:\毕业设计\frontend\src\views\TimelineView.vue"
part = """<template>
  <div class="container tl-page">
    <h1 class="section-title">文物时间轴</h1>
    <div class="section-sub">从夏商到明清，按朝代浏览馆藏 · 共 {{ total }} 件</div>

    <div v-loading="loading" class="track-wrap card">
      <div class="track">
        <div
          v-for="g in groups"
          :key="g.id"
          class="node"
          :class="{ active: activeId === g.id }"
          @click="select(g)"
        >
          <span class="dot"></span>
          <span class="era">{{ g.name }}</span>
          <span class="cnt">{{ g.items.length }}</span>
        </div>
      </div>
    </div>

    <div class="cur-head">
      <h2 class="section-title">{{ current?.name || '全部' }}</h2>
      <span class="muted">{{ currentItems.length }} 件</span>
    </div>

    <div class="grid">
      <RelicCard v-for="r in currentItems" :key="r.id" :relic="r" />
    </div>
    <el-empty v-if="!loading && !currentItems.length" description="该朝代暂无藏品" />
  </div>
</template>
"""
open(p, "w", encoding="utf-8", newline="").write(part)
print("模板已写入")