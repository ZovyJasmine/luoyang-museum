p = r"D:\毕业设计\backend\src\main\java\com\luoyang\museum\config\WebMvcConfig.java"
s = open(p, encoding="utf-8").read()
old = '.excludePathPatterns("/api/user/login", "/api/user/register");'
new = '.excludePathPatterns("/api/user/login", "/api/user/register", "/api/user/forgot/**");'
assert old in s
s = s.replace(old, new, 1)
open(p, "w", encoding="utf-8", newline="").write(s)
print("白名单已加 /api/user/forgot/**")