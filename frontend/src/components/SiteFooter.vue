<template>
  <footer class="site-footer">
    <div class="container footer-inner">
      <div>
        <strong>洛阳博物馆 · 文物展示平台</strong>
        <p>数据来源：洛阳博物馆官网「典藏精选」栏目　　本项目为毕业设计作品，非官方站点</p>
      </div>
      <div class="links">
        <router-link to="/relics">文物图谱</router-link>
        <router-link to="/map">出土地图</router-link>
        <router-link to="/recognize">拍照识别</router-link>
      </div>
    </div>
  </footer>
</template>

<style scoped>
.site-footer {
  background: #2b201c;
  color: #d8cfc2;
  padding: 26px 0;
  font-size: 13px;
  margin-top: 40px;
}
.footer-inner { display: flex; justify-content: space-between; gap: 20px; flex-wrap: wrap; }
.footer-inner strong { color: #fff; letter-spacing: 1px; }
.footer-inner p { margin: 6px 0 0; font-size: 12px; color: #a89c8c; }
.links { display: flex; gap: 18px; align-items: center; }
.links a:hover { color: #fff; }
</style>
