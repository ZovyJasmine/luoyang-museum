R = r"D:\毕业设计\frontend\src"
NL = chr(10)

# 路由
p = R + r"\router\index.js"
s = open(p, encoding="utf-8").read()
if "timeline" not in s:
    s = s.replace("  { path: '/map', name: 'map', component: () => import('@/views/MapView.vue') },",
                  "  { path: '/map', name: 'map', component: () => import('@/views/MapView.vue') }," + NL +
                  "  { path: '/timeline', name: 'timeline', component: () => import('@/views/TimelineView.vue') },", 1)
    open(p, "w", encoding="utf-8", newline="").write(s)
    print("路由已加 timeline")

# 导航
p = R + r"\components\SiteHeader.vue"
s = open(p, encoding="utf-8").read()
if "/timeline" not in s:
    s = s.replace('        <router-link to="/map" class="nav-link">出土地图</router-link>',
                  '        <router-link to="/timeline" class="nav-link">文物时间轴</router-link>' + NL +
                  '        <router-link to="/map" class="nav-link">出土地图</router-link>', 1)
    open(p, "w", encoding="utf-8", newline="").write(s)
    print("导航已加时间轴")