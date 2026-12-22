B = r"D:\毕业设计\backend\src\main\java\com\luoyang\museum"

# ChatMessage 加 conditions
p = B + r"\entity\ChatMessage.java"
s = open(p, encoding="utf-8").read()
if "conditions" not in s:
    s = s.replace("    private String intent;",
                  "    private String intent;" + chr(10) + chr(10) + "    /** 本轮检索条件 JSON，供下一轮指代复用 */" + chr(10) + "    private String conditions;", 1)
    open(p, "w", encoding="utf-8", newline="").write(s)
    print("ChatMessage 已加 conditions")