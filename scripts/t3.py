p = r"D:\毕业设计\backend\src\main\java\com\luoyang\museum\util\JwtUtil.java"
s = open(p, encoding="utf-8").read()

old = """    /** scope 用于区分前台用户与后台管理员，避免两种令牌互相冒用 */
    public String generate(Long id, String username, String scope) {
        Date now = new Date();
        Date expireAt = new Date(now.getTime() + expireMinutes * 60 * 1000);
        return Jwts.builder()
                .subject(String.valueOf(id))
                .claim("scope", scope)
                .claim("username", username)
                .issuedAt(now)
                .expiration(expireAt)
                .signWith(key())
                .compact();
    }"""
new = """    /** scope 用于区分前台用户与后台管理员，避免两种令牌互相冒用 */
    public String generate(Long id, String username, String scope) {
        return generate(id, username, scope, null);
    }

    /** 前台用户令牌额外带 tokenVersion，改密码后旧令牌立即失效 */
    public String generate(Long id, String username, String scope, Integer tokenVersion) {
        Date now = new Date();
        Date expireAt = new Date(now.getTime() + expireMinutes * 60 * 1000);
        var builder = Jwts.builder()
                .subject(String.valueOf(id))
                .claim("scope", scope)
                .claim("username", username)
                .issuedAt(now)
                .expiration(expireAt);
        if (tokenVersion != null) {
            builder.claim("ver", tokenVersion);
        }
        return builder.signWith(key()).compact();
    }"""
assert old in s, "未匹配"
s = s.replace(old, new, 1)
open(p, "w", encoding="utf-8", newline="").write(s)
print("JwtUtil 已加 tokenVersion 重载")