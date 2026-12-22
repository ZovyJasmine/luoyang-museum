p = r"D:\毕业设计\backend\src\main\java\com\luoyang\museum\util\JwtUtil.java"
s = open(p, encoding="utf-8").read()
if "tokenVersion" not in s:
    old = "    public String generate(Long id, String username, String scope) {"
    new = ("    public String generate(Long id, String username, String scope) {" + chr(10) +
           "        return generate(id, username, scope, null);" + chr(10) +
           "    }" + chr(10) + chr(10) +
           "    /** 前台用户令牌额外带 tokenVersion，改密码后旧令牌立即失效 */" + chr(10) +
           "    public String generate(Long id, String username, String scope, Integer tokenVersion) {")
    assert old in s
    s = s.replace(old, new, 1)

    old2 = """        return Jwts.builder()
                .subject(String.valueOf(id))
                .claim("scope", scope)
                .issuedAt(now)
                .expiration(expireAt)
                .signWith(key())
                .compact();"""
    new2 = """        var builder = Jwts.builder()
                .subject(String.valueOf(id))
                .claim("scope", scope)
                .issuedAt(now)
                .expiration(expireAt);
        if (tokenVersion != null) {
            builder.claim("ver", tokenVersion);
        }
        return builder.signWith(key()).compact();"""
    assert old2 in s
    s = s.replace(old2, new2, 1)
    open(p, "w", encoding="utf-8", newline="").write(s)
    print("JwtUtil 已改")
else:
    print("已存在")