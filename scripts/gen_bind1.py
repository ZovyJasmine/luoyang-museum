B = r"D:\毕业设计\backend\src\main\java\com\luoyang\museum"
NL = chr(10)

# 1) 登录响应加 id
p = B + r"\vo\UserLoginVO.java"
s = open(p, encoding="utf-8").read()
if "private Long id;" not in s:
    s = s.replace("    @Schema(description = \"访问令牌，请求时放在 Authorization: Bearer xxx\")",
                  "    @Schema(description = \"用户ID\")\n    private Long id;\n\n    @Schema(description = \"访问令牌，请求时放在 Authorization: Bearer xxx\")", 1)
    open(p, "w", encoding="utf-8", newline="").write(s)
    print("UserLoginVO 已加 id")

p = B + r"\service\impl\UserAuthServiceImpl.java"
s = open(p, encoding="utf-8").read()
if "vo.setId(user.getId());" not in s:
    s = s.replace("        UserLoginVO vo = new UserLoginVO();",
                  "        UserLoginVO vo = new UserLoginVO();" + NL + "        vo.setId(user.getId());", 1)
    open(p, "w", encoding="utf-8", newline="").write(s)
    print("登录响应已带 id")

# 2) ChatSession 加 userId
p = B + r"\entity\ChatSession.java"
s = open(p, encoding="utf-8").read()
if "private Long userId;" not in s:
    s = s.replace("    private String sessionKey;",
                  "    private String sessionKey;" + NL + NL + "    /** 关联的前台用户，匿名会话为 null */" + NL + "    private Long userId;", 1)
    open(p, "w", encoding="utf-8", newline="").write(s)
    print("ChatSession 已加 userId")

# 3) ensureSession 解析 u{id}
p = B + r"\controller\AgentController.java"
s = open(p, encoding="utf-8").read()
old = """        if (session == null) {
            session = new ChatSession();
            session.setSessionKey(key);
            chatSessionMapper.insert(session);
        }"""
new = """        if (session == null) {
            session = new ChatSession();
            session.setSessionKey(key);
            // 登录用户前端传 u{userId}，这里解析出来挂到会话上，便于按账号看历史
            if (key.matches("u\\\\d+")) {
                session.setUserId(Long.valueOf(key.substring(1)));
            }
            chatSessionMapper.insert(session);
        }"""
assert old in s
s = s.replace(old, new, 1)
open(p, "w", encoding="utf-8", newline="").write(s)
print("ensureSession 已解析用户ID")