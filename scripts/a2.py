p = r"D:\毕业设计\ai-service\app.py"
s = open(p, encoding="utf-8").read()

# 意图识别只看最近 1 轮，避免被更早的话题带偏
n = s.count("msgs += _trim_history(history, rounds=2, max_len=100)")
s = s.replace("msgs += _trim_history(history, rounds=2, max_len=100)",
              "msgs += _trim_history(history, rounds=1, max_len=100)")
print("意图识别上下文改为 1 轮，替换", n, "处")

# 提示词补一条：指代优先最近一轮
old = "- 注意：用户说「它们」「这些」「刚才那些」时指代上一轮的**多件**文物，不要收窄成一件；"
new = ("- 【重要】「它们」「这些」「刚才那些」「它」优先指代**最近一轮**提到的内容；" + chr(10) +
       "  即使更早的轮次里提过别的分类，也不要沿用更早的条件，除非用户明确说出那个分类或名称；" + chr(10) +
       "- 用户说「它们」「这些」时指代上一轮的**多件**文物，不要收窄成一件；")
assert old in s
s = s.replace(old, new, 1)

open(p, "w", encoding="utf-8", newline="").write(s)
print("提示词已加入『优先最近一轮』规则")