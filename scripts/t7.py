p = r"D:\毕业设计\backend\src\main\java\com\luoyang\museum\config\UserAuthInterceptor.java"
s = open(p, encoding="utf-8").read()

s = s.replace("import com.luoyang.museum.util.JwtUtil;",
              "import com.luoyang.museum.entity.SysUser;\nimport com.luoyang.museum.mapper.SysUserMapper;\nimport com.luoyang.museum.util.JwtUtil;", 1)
s = s.replace("    private final JwtUtil jwtUtil;",
              "    private final JwtUtil jwtUtil;\n    private final SysUserMapper userMapper;", 1)

old = """            request.setAttribute("userId", Long.valueOf(claims.getSubject()));
            request.setAttribute("userName", claims.get("username", String.class));
            return true;"""
new = """            Long userId = Long.valueOf(claims.getSubject());

            // 每次请求校验账号状态与令牌版本：
            // 账号被删除 / 禁用、或改过密码（版本 +1）后，旧令牌立即失效
            SysUser user = userMapper.selectById(userId);
            if (user == null) {
                writeUnauthorized(response, "账号不存在，请重新登录");
                return false;
            }
            if (user.getStatus() == null || user.getStatus() != 1) {
                writeUnauthorized(response, "账号已被禁用");
                return false;
            }
            Integer tokenVersion = claims.get("ver", Integer.class);
            int currentVersion = user.getTokenVersion() == null ? 0 : user.getTokenVersion();
            if (tokenVersion != null && tokenVersion != currentVersion) {
                writeUnauthorized(response, "登录已失效，请重新登录");
                return false;
            }

            request.setAttribute("userId", userId);
            request.setAttribute("userName", claims.get("username", String.class));
            return true;"""
assert old in s
s = s.replace(old, new, 1)
open(p, "w", encoding="utf-8", newline="").write(s)
print("拦截器已校验账号状态与令牌版本")