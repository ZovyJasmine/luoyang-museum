p = r"D:\毕业设计\ai-service\app.py"
lines = open(p, encoding="utf-8").read().split(chr(10))
fixed = 0
for i in range(1, len(lines)):
    if lines[i].startswith("        tool_calls = [{'function': {'name': reuse_tool") and lines[i-1].startswith("            reuse_tool"):
        lines[i] = "    " + lines[i]
        fixed += 1
open(p, "w", encoding="utf-8", newline="").write(chr(10).join(lines))
print("修复缩进", fixed, "处")