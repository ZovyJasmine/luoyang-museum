p = r"D:\毕业设计\ai-service\app.py"
lines = open(p, encoding="utf-8").read().split(chr(10))
fixed = False
for i in range(len(lines) - 1):
    if lines[i].strip().startswith("raw_answer = _llm(ctx_msgs") and lines[i + 1].strip().startswith("answer = (json"):
        indent = lines[i][:len(lines[i]) - len(lines[i].lstrip())]
        lines.insert(i + 1, indent + "try:")
        fixed = True
        break
open(p, "w", encoding="utf-8", newline="").write(chr(10).join(lines))
print("fixed" if fixed else "not found")