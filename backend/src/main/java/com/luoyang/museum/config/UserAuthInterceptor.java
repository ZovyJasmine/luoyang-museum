package com.luoyang.museum.config;

import com.luoyang.museum.entity.SysUser;
import com.luoyang.museum.mapper.SysUserMapper;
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
    private final SysUserMapper userMapper;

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
            Long userId = Long.valueOf(claims.getSubject());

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
            return true;
        } catch (Exception e) {
            writeUnauthorized(response, "登录已过期，请重新登录");
            return false;
        }
    }

    private void writeUnauthorized(HttpServletResponse response, String msg) throws IOException {
        response.setStatus(HttpServletResponse.SC_OK);
        response.setContentType("application/json;charset=UTF-8");
        response.getWriter().write("{\"code\":401,\"msg\":\"" + msg + "\",\"data\":null}");
    }
}
