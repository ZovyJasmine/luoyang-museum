<template>
  <div class="home">
    <!-- 首屏 -->
    <section class="hero">
      <div class="container hero-inner">
        <div class="hero-text">
          <div class="eyebrow">十三朝古都 · 河洛文明</div>
          <h1>洛阳博物馆<br /><span>文物展示平台</span></h1>
          <p class="lead">
            汇集 {{ stats.relics }} 件馆藏精品，跨越 {{ stats.dynasties }} 个历史时期。
            看文物、听讲解、寻出土地，用图像识别认识每一件国宝。
          </p>
          <div class="hero-actions">
            <router-link to="/relics"><el-button type="primary" size="large">浏览文物</el-button></router-link>
            <router-link to="/map"><el-button size="large" plain>出土地图</el-button></router-link>
          </div>
          <div class="stats">
            <div><b>{{ stats.relics }}</b><span>件文物</span></div>
            <div><b>{{ stats.dynasties }}</b><span>个朝代</span></div>
            <div><b>{{ stats.categories }}</b><span>大分类</span></div>
            <div><b>{{ stats.sites }}</b><span>处出土地</span></div>
          </div>
        </div>
        <div class="hero-img">
          <img :src="heroImage" alt="东汉石辟邪" />
        </div>
      </div>
    </section>

    <!-- 每日一物 -->
    <section v-if="daily" class="container daily-wrap">
      <h2 class="section-title">每日一物</h2>
      <div class="section-sub">每天认识一件文物</div>
      <router-link :to="`/relics/${daily.id}`" class="daily card">
        <div class="daily-img"><img :src="daily.coverUrl" :alt="daily.name" /></div>
        <div class="daily-body">
          <div class="daily-tags">
            <span>{{ daily.dynastyName }}</span><span>{{ daily.categoryName }}</span>
          </div>
          <h3>{{ daily.name }}</h3>
          <p>{{ daily.summary }}</p>
          <span class="daily-more">阅读全文 →</span>
        </div>
      </router-link>
    </section>

    <!-- 三大功能 -->
    <section class="container features">
      <router-link to="/relics" class="feature">
        <div class="ico">器</div>
        <h3>文物图谱</h3>
        <p>按朝代与分类浏览，查看尺寸、出土地与详细介绍</p>
      </router-link>
      <router-link to="/map" class="feature">
        <div class="ico">图</div>
        <h3>出土地图</h3>
        <p>在洛阳地图上定位每件文物的出土地，按地点聚合查看</p>
      </router-link>
      <router-link to="/recognize" class="feature">
        <div class="ico">识</div>
        <h3>拍照识别</h3>
        <p>上传或拍摄一件文物，快速找到最相似的馆藏记录</p>
      </router-link>
    </section>

    <!-- 猜你喜欢（登录后按行为推荐） -->
    <section v-if="userStore.token && recommend.length" class="container block">
      <div class="block-head">
        <div>
          <h2 class="section-title">猜你喜欢</h2>
          <div class="section-sub">根据你的浏览、收藏与提问推荐</div>
        </div>
      </div>
      <div class="grid">
        <RelicCard v-for="r in recommend" :key="r.id" :relic="r" />
      </div>
    </section>

    <!-- 精选文物 -->
    <section class="container block">
      <div class="block-head">
        <div>
          <h2 class="section-title">馆藏精选</h2>
          <div class="section-sub">洛阳博物馆代表性藏品</div>
        </div>
        <router-link to="/relics" class="more">查看全部 →</router-link>
      </div>
      <div v-loading="loading" class="grid">
        <RelicCard v-for="r in featured" :key="r.id" :relic="r" />
      </div>
    </section>

  </div>
</template>

<script setup>
import { onMounted, reactive, ref, watch } from 'vue'
import RelicCard from '@/components/RelicCard.vue'
import { getFeatured, getDaily, getCategories, getSites, getUserRecommend } from '@/api'
import { userStore } from '@/stores/user'

const heroImage = '/uploads/43-石辟邪.png'
const recommend = ref([])
const featured = ref([])
const daily = ref(null)
const loading = ref(true)
const stats = reactive({ relics: 63, dynasties: 20, categories: 6, sites: 42 })

async function loadRecommend() {
  if (!userStore.token) {
    recommend.value = []
    return
  }
  try {
    recommend.value = (await getUserRecommend(6)) || []
  } catch (e) {
    recommend.value = []
  }
}

watch(() => userStore.token, loadRecommend)

onMounted(async () => {
  loadRecommend()
  try {
    const [f, d, dyn, cat, sites] = await Promise.all([
      getFeatured(8),
      getDaily().catch(() => null),
      getCategories('dynasty'),
      getCategories('category'),
      getSites()
    ])
    featured.value = f || []
    daily.value = d || null
    if (dyn) stats.dynasties = dyn.length
    if (cat) stats.categories = cat.length
    if (sites) stats.sites = sites.length
  } finally {
    loading.value = false
  }
})
</script>

<style scoped>
.hero {
  background:
    radial-gradient(1200px 420px at 80% 10%, rgba(184, 145, 47, .13), transparent 60%),
    linear-gradient(180deg, #fbf7ef 0%, #f7f3ea 100%);
  border-bottom: 1px solid var(--ly-line);
}
.hero-inner {
  display: grid;
  grid-template-columns: 1.05fr .95fr;
  align-items: center;
  gap: 30px;
  padding-top: 54px;
  padding-bottom: 54px;
}
.eyebrow { font-size: 13px; color: var(--ly-gold); letter-spacing: 4px; margin-bottom: 14px; }
.hero h1 {
  font-family: "Songti SC", "SimSun", serif;
  font-size: 46px; line-height: 1.25; margin: 0 0 18px;
  color: #3a2a22; letter-spacing: 4px;
}
.hero h1 span { color: var(--ly-red); }
.lead { font-size: 14.5px; line-height: 1.9; color: #6d6459; max-width: 520px; margin: 0 0 24px; }
.hero-actions { display: flex; gap: 12px; margin-bottom: 34px; }
.stats { display: flex; gap: 34px; }
.stats div { display: flex; flex-direction: column; }
.stats b { font-family: "Songti SC", serif; font-size: 26px; color: var(--ly-red); line-height: 1.2; }
.stats span { font-size: 12px; color: var(--ly-muted); margin-top: 2px; }
.hero-img { display: flex; justify-content: center; align-items: center; }
.hero-img img {
  width: 100%; max-width: 440px; max-height: 400px; object-fit: contain;
  filter: drop-shadow(0 18px 30px rgba(80, 40, 20, .18));
}

.daily-wrap {
  margin-top: 24px;
}

.features {
  display: grid; grid-template-columns: repeat(3, 1fr); gap: 18px;
  margin-top: 42px;
}
.feature {
  background: #fff; border-radius: var(--ly-radius); padding: 22px 20px;
  box-shadow: 0 6px 22px rgba(70, 45, 25, .09); transition: .22s;
}
.feature:hover { transform: translateY(-4px); box-shadow: 0 12px 30px rgba(70, 45, 25, .14); }
.ico {
  width: 38px; height: 38px; border-radius: 9px; background: #f6efe2; color: var(--ly-red);
  display: flex; align-items: center; justify-content: center;
  font-family: "Songti SC", serif; font-size: 19px; margin-bottom: 12px;
}
.feature h3 { margin: 0 0 6px; font-size: 16px; color: #2f2f2f; }
.feature p { margin: 0; font-size: 12.5px; line-height: 1.65; color: var(--ly-muted); }

.block { margin-top: 46px; }
.block-head { display: flex; justify-content: space-between; align-items: flex-end; margin-bottom: 18px; }
.more { font-size: 13px; color: var(--ly-red); }
.more:hover { text-decoration: underline; }
.grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 18px; min-height: 120px; }

.daily { display: grid; grid-template-columns: 300px 1fr; overflow: hidden; }
.daily-img { background: #f3eee3; display: flex; align-items: center; justify-content: center; min-height: 220px; }
.daily-img img { width: 100%; height: 100%; max-height: 260px; object-fit: contain; }
.daily-body { padding: 24px 26px; }
.daily-tags { display: flex; gap: 8px; margin-bottom: 10px; }
.daily-tags span { font-size: 11px; color: #8a6a3a; background: #f6efe2; padding: 2px 9px; border-radius: 10px; }
.daily-body h3 { font-family: "Songti SC", serif; font-size: 21px; margin: 0 0 10px; letter-spacing: 1px; }
.daily-body p { font-size: 13.5px; line-height: 1.85; color: #6d6459; margin: 0 0 14px; }
.daily-more { font-size: 13px; color: var(--ly-red); }

@media (max-width: 992px) {
  .hero-inner { grid-template-columns: 1fr; }
  .hero-img { order: -1; }
  .hero-img img { max-height: 260px; }
  .hero h1 { font-size: 34px; }
  .features { grid-template-columns: 1fr; margin-top: 18px; }
  .grid { grid-template-columns: repeat(2, 1fr); }
  .daily { grid-template-columns: 1fr; }
}
</style>
