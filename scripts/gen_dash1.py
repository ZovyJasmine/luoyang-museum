p = r"D:\毕业设计\frontend\src\views\admin\AdminDashboard.vue"
part = """<template>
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
"""
open(p, "w", encoding="utf-8", newline="").write(part)
print("模板已写入")