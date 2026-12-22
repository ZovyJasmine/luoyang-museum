p = r"D:\毕业设计\backend\src\main\java\com\luoyang\museum\service\impl\UserAuthServiceImpl.java"
s = open(p, encoding="utf-8").read()
old = "    private UserLoginVO buildLoginVO(SysUser user) {" + chr(10) + "        UserLoginVO vo = new UserLoginVO();"
new = old + chr(10) + "        vo.setId(user.getId());"
if "vo.setId(user.getId());" in s.split("private UserLoginVO buildLoginVO")[1][:300]:
    print("已存在")
else:
    assert old in s
    s = s.replace(old, new, 1)
    open(p, "w", encoding="utf-8", newline="").write(s)
    print("buildLoginVO 已加 setId")