p = r"D:\毕业设计\ai-service\app.py"
s = open(p, encoding="utf-8").read()

old = "- detail：问某一件具体文物的情况"
new = ("- detail：问某一件具体文物的情况" + chr(10) +
       "- 注意：用户说「它们」「这些」「刚才那些」时指代上一轮的**多件**文物，不要收窄成一件；" + chr(10) +
       "  如果上一轮是按朝代/分类查出的一批，就沿用上一轮的条件")
assert old in s
s = s.replace(old, new, 1)

old2 = '问：你好' + chr(10) + '答：{"intent":"chat","dynasty":"","category":"","keyword":""}'
new2 = ('问：你好' + chr(10) +
        '答：{"intent":"chat","dynasty":"","category":"","keyword":""}' + chr(10) +
        '（上下文示例）上一轮问：唐代有哪些唐三彩？' + chr(10) +
        '问：它们都是在哪出土的？' + chr(10) +
        '答：{"intent":"search","dynasty":"唐","category":"陶器","keyword":"三彩"}')
assert old2 in s
s = s.replace(old2, new2, 1)

open(p, "w", encoding="utf-8", newline="").write(s)
print("意图提示词已补充复数指代规则")