p = r"D:\毕业设计\frontend\src\views\RecognizeView.vue"
s = open(p, encoding="utf-8").read()

if "useRoute" not in s:
    s = s.replace("import { onBeforeUnmount, ref } from 'vue'",
                  "import { onBeforeUnmount, onMounted, ref } from 'vue'\nimport { useRoute } from 'vue-router'", 1)

if "demo" not in s.split("</script>")[0].lower() or "?demo" not in s:
    block = '''const route = useRoute()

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

'''
    s = s.replace("onBeforeUnmount(stopCam)", block + "onBeforeUnmount(stopCam)", 1)
    open(p, "w", encoding="utf-8", newline="").write(s)
    print("已加 ?demo=1 演示模式")
else:
    print("已存在")