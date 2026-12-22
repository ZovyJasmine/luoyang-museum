p = r"D:\毕业设计\frontend\src\views\MapView.vue"
s = open(p, encoding="utf-8").read()
old = """    const el = document.querySelector('.amap-info-content')
    if (!el) return
    el.style.maxHeight = '360px'
    el.style.overflowY = 'auto'
    el.style.overscrollBehavior = 'contain'"""
new = """    const el = document.querySelector('.iw') || document.querySelector('.amap-info-content')
    if (!el) return
    el.style.overscrollBehavior = 'contain'"""
assert old in s
s = s.replace(old, new, 1)
open(p, "w", encoding="utf-8", newline="").write(s)
print("滚轮监听已挂到 .iw 上")