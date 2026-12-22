p = r"D:\毕业设计\ai-service\app.py"
lines = open(p, encoding="utf-8").read().split(chr(10))
done = False
for i, line in enumerate(lines):
    if "raw_answer = _llm([{'role': 'user', 'content': ANSWER_PROMPT.format" in line:
        indent = line[:len(line) - len(line.lstrip())]
        lines[i] = indent + "ctx_msgs = _trim_history(history, rounds=2, max_len=150)"
        lines[i + 1] = indent + "ctx_msgs.append({'role': 'user', 'content': ANSWER_PROMPT.format(question=question, context=context)})"
        lines.insert(i + 2, indent + "raw_answer = _llm(ctx_msgs, fmt=ANSWER_SCHEMA, max_tokens=420).strip()")
        del lines[i + 3]
        done = True
        break
assert done, "未找到目标行"
open(p, "w", encoding="utf-8", newline="").write(chr(10).join(lines))
print("非流式问答分支已改为带上下文")