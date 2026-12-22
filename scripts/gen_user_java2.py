import os
B = r"D:\毕业设计\backend\src\main\java\com\luoyang\museum"

# 1) JwtUtil 加 scope
p = os.path.join(B, r"util\JwtUtil.java")
s = open(p, encoding="utf-8").read()
if 'scope' not in s:
    s = s.replace("""    public String generate(Long adminId, String username) {
        Date now = new Date();""", """    public String generate(Long adminId, String username) {
        return generate(adminId, username, "admin");
    }

    /** scope 用于区分前台用户与后台管理员，避免两种令牌互相冒用 */
    public String generate(Long id, String username, String scope) {
        Date now = new Date();""", 1)
    s = s.replace("""                .subject(String.valueOf(adminId))""", """                .subject(String.valueOf(id))
                .claim("scope", scope)""", 1)
    open(p, "w", encoding="utf-8", newline="").write(s)
    print("JwtUtil 已加 scope")

# 2) 用户鉴权拦截器
p = os.path.join(B, r"config\UserAuthInterceptor.java")
open(p, "w", encoding="utf-8", newline="").write("""package com.luoyang.museum.config;

import com.luoyang.museum.util.JwtUtil;
import io.jsonwebtoken.Claims;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpMethod;
import org.springframework.stereotype.Component;
import org.springframework.web.servlet.HandlerInterceptor;

import java.io.IOException;

/**
 * 前台用户接口鉴权。
 * 只拦 /api/user/**（注册、登录除外），并校验令牌 scope 必须是 user，
 * 防止拿管理员令牌冒充普通用户。
 */
@Component
@RequiredArgsConstructor
public class UserAuthInterceptor implements HandlerInterceptor {

    private static final String BEARER_PREFIX = "Bearer ";

    private final JwtUtil jwtUtil;

    @Override
    public boolean preHandle(HttpServletRequest request, HttpServletResponse response, Object handler)
            throws IOException {
        if (HttpMethod.OPTIONS.matches(request.getMethod())) {
            return true;
        }
        String header = request.getHeader("Authorization");
        if (header == null || !header.startsWith(BEARER_PREFIX)) {
            writeUnauthorized(response, "请先登录");
            return false;
        }
        try {
            Claims claims = jwtUtil.parse(header.substring(BEARER_PREFIX.length()));
            if (!"user".equals(claims.get("scope", String.class))) {
                writeUnauthorized(response, "请使用普通用户账号登录");
                return false;
            }
            request.setAttribute("userId", Long.valueOf(claims.getSubject()));
            request.setAttribute("userName", claims.get("username", String.class));
            return true;
        } catch (Exception e) {
            writeUnauthorized(response, "登录已过期，请重新登录");
            return false;
        }
    }

    private void writeUnauthorized(HttpServletResponse response, String msg) throws IOException {
        response.setStatus(HttpServletResponse.SC_OK);
        response.setContentType("application/json;charset=UTF-8");
        response.getWriter().write("{\\"code\\":401,\\"msg\\":\\"" + msg + "\\",\\"data\\":null}");
    }
}
""")
print("UserAuthInterceptor 已生成")