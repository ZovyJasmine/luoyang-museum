p = r"D:\毕业设计\backend\src\main\java\com\luoyang\museum\entity\SysUser.java"
s = open(p, encoding="utf-8").read()
if "tokenVersion" not in s:
    s = s.replace("    private Integer status;", "    private Integer status;" + chr(10) + chr(10) + "    /** 令牌版本：改密码后 +1，旧令牌立即失效 */" + chr(10) + "    private Integer tokenVersion;", 1)
    open(p, "w", encoding="utf-8", newline="").write(s)
    print("SysUser 已加 tokenVersion")
else:
    print("已存在")