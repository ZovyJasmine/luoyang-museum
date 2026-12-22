p = r"D:\毕业设计\frontend\src\views\MapView.vue"
s = open(p, encoding="utf-8").read()

# 1) 点击地图空白处关闭弹窗
old_map = """  info = new AMap.InfoWindow({ offset: new AMap.Pixel(0, -16), anchor: 'bottom-center', isCustom: false })"""
new_map = """  info = new AMap.InfoWindow({ offset: new AMap.Pixel(0, -16), anchor: 'bottom-center', isCustom: false })

  // 点地图空白处关闭弹窗；300ms 内刚点过标记的不算（避免点了标记又被关掉）
  map.on('click', () => {
    if (Date.now() - lastMarkerClick < 300) return
    if (info) info.close()
    map.setStatus({ scrollWheel: true })
  })"""
assert old_map in s
s = s.replace(old_map, new_map, 1)

# 2) 标记点击记录时间
old_marker = "    marker.on('click', () => { activeId.value = s.id; openInfo(s) })"
new_marker = "    marker.on('click', () => { activeId.value = s.id; lastMarkerClick = Date.now(); openInfo(s) })"
assert old_marker in s
s = s.replace(old_marker, new_marker, 1)

# 3) 声明变量
s = s.replace("let map = null\nlet info = null", "let map = null\nlet info = null\nlet lastMarkerClick = 0", 1)

# 4) 打开弹窗后：内部可滚动，且滚轮不缩放地图
old_open = """  info.open(map, new AMap.LngLat(Number(s.lng), Number(s.lat)))"""
new_open = """  info.open(map, new AMap.LngLat(Number(s.lng), Number(s.lat)))

  // 弹窗内容挂在 body 下，滚轮会冒泡给地图导致缩放。
  // 鼠标进入时关掉地图滚轮缩放，离开再打开，这样列表可以正常滚动。
  requestAnimationFrame(() => {
    const el = document.querySelector('.amap-info-content')
    if (!el) return
    el.style.maxHeight = '360px'
    el.style.overflowY = 'auto'
    el.style.overscrollBehavior = 'contain'
    el.onmouseenter = () => map.setStatus({ scrollWheel: false })
    el.onmouseleave = () => map.setStatus({ scrollWheel: true })
    el.onwheel = (e) => e.stopPropagation()
  })"""
assert old_open in s
s = s.replace(old_open, new_open, 1)

open(p, "w", encoding="utf-8", newline="").write(s)
print("地图弹窗交互已修复")