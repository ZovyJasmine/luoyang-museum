p = r"D:\毕业设计\backend\src\main\java\com\luoyang\museum\controller\AgentController.java"
s = open(p, encoding="utf-8").read()
s = s.replace('if (!line.startsWith("data: ")) {', 'if (!line.startsWith("data:")) {', 1)
s = s.replace('String payload = line.substring(6);', 'String payload = line.substring(5).trim();', 1)
open(p, "w", encoding="utf-8", newline="").write(s)
print("已修正 SSE 解析（data: 无空格）")