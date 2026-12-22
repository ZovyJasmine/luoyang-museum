p = r"D:\毕业设计\backend\src\main\java\com\luoyang\museum\service\impl\UserAuthServiceImpl.java"
s = open(p, encoding="utf-8").read()
s = s.replace("        user.setStatus(1);", "        user.setStatus(1);" + chr(10) + "        user.setTokenVersion(0);", 1)
old = '        vo.setToken(jwtUtil.generate(user.getId(), user.getUsername(), "user"));'
new = ("        int ver = user.getTokenVersion() == null ? 0 : user.getTokenVersion();" + chr(10) +
       '        vo.setToken(jwtUtil.generate(user.getId(), user.getUsername(), "user", ver));')
assert old in s
s = s.replace(old, new, 1)
open(p, "w", encoding="utf-8", newline="").write(s)
print("登录令牌已带版本")