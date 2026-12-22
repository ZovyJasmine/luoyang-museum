<template>
  <router-link :to="`/relics/${relic.id}`" class="relic-card">
    <div class="thumb">
      <img :src="relic.coverUrl || '/uploads/placeholder.svg'" :alt="relic.name" loading="lazy" />
      <span v-if="relic.levelName" class="level">{{ relic.levelName }}</span>
    </div>
    <div class="body">
      <h3>{{ relic.name }}</h3>
      <div class="tags">
        <span v-if="relic.dynastyName">{{ relic.dynastyName }}</span>
        <span v-if="relic.categoryName">{{ relic.categoryName }}</span>
      </div>
      <p v-if="relic.summary">{{ relic.summary }}</p>
    </div>
  </router-link>
</template>

<script setup>
defineProps({ relic: { type: Object, required: true } })
</script>

<style scoped>
.relic-card {
  display: block;
  background: #fff;
  border-radius: var(--ly-radius);
  overflow: hidden;
  box-shadow: var(--ly-shadow);
  transition: transform .22s ease, box-shadow .22s ease;
}
.relic-card:hover { transform: translateY(-4px); box-shadow: 0 10px 26px rgba(80, 40, 20, .14); }
.thumb { position: relative; aspect-ratio: 4 / 3; background: #f1ece1; overflow: hidden; }
.thumb img { width: 100%; height: 100%; object-fit: contain; transition: transform .35s ease; }
.relic-card:hover .thumb img { transform: scale(1.05); }
.level {
  position: absolute; left: 10px; top: 10px;
  background: rgba(122, 28, 28, .9); color: #fff;
  font-size: 11px; padding: 2px 8px; border-radius: 10px;
}
.body { padding: 12px 14px 16px; }
h3 {
  margin: 0 0 8px;
  font-family: "Songti SC", "SimSun", serif;
  font-size: 17px; color: #2f2f2f; letter-spacing: 1px;
  white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
}
.tags { display: flex; gap: 6px; margin-bottom: 8px; }
.tags span {
  font-size: 11px; color: #8a6a3a; background: #f6efe2;
  padding: 2px 8px; border-radius: 10px;
}
p {
  margin: 0; font-size: 12.5px; line-height: 1.6; color: #7b7469;
  display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden;
}
</style>
