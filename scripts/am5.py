p = r"D:\毕业设计\backend\src\main\java\com\luoyang\museum\controller\AgentController.java"
lines = open(p, encoding="utf-8").read().split(chr(10))
done = False
for i, line in enumerate(lines):
    if "String historyJson = objectMapper.writeValueAsString(history);" in line:
        indent = line[:len(line) - len(line.lstrip())]
        lines[i] = indent + "String historyJson;"
        lines.insert(i + 1, indent + "try {")
        lines.insert(i + 2, indent + "    historyJson = objectMapper.writeValueAsString(history);")
        lines.insert(i + 3, indent + "} catch (Exception e) {")
        lines.insert(i + 4, indent + '    historyJson = "[]";')
        lines.insert(i + 5, indent + "}")
        done = True
        break
open(p, "w", encoding="utf-8", newline="").write(chr(10).join(lines))
print("fixed" if done else "not found")