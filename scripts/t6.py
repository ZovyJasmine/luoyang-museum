p = r"D:\毕业设计\backend\src\main\java\com\luoyang\museum\service\impl\UserAuthServiceImpl.java"
s = open(p, encoding="utf-8").read()
old = ("        SysUser update = new SysUser();" + chr(10) +
       "        update.setId(user.getId());" + chr(10) +
       "        update.setPassword(passwordEncoder.encode(newPassword));" + chr(10) +
       "        userMapper.updateById(update);")
new = ("        int nextVersion = (user.getTokenVersion() == null ? 0 : user.getTokenVersion()) + 1;" + chr(10) +
       "        SysUser update = new SysUser();" + chr(10) +
       "        update.setId(user.getId());" + chr(10) +
       "        update.setPassword(passwordEncoder.encode(newPassword));" + chr(10) +
       "        update.setTokenVersion(nextVersion);" + chr(10) +
       "        userMapper.updateById(update);")
assert old in s
s = s.replace(old, new, 1)
open(p, "w", encoding="utf-8", newline="").write(s)
print("重置密码时版本 +1")