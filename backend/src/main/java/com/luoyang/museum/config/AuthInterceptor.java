package com.luoyang.museum.config;

import com.luoyang.museum.annotation.RequireRole;
import com.luoyang.museum.entity.SysUser;
import com.luoyang.museum.mapper.SysUserMapper;
import com.luoyang.museum.util.JwtUtil;
import io.jsonwebtoken.Claims;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpMethod;
import org.springframework.stereotype.Component;
import org.springframework.web.method.HandlerMethod;
import org.springframework.web.servlet.HandlerInterceptor;

import java.io.IOException;

/**
 * 后台接口鉴权拦截器。
 *
 * 三件事：
 * 1. 校验令牌是否合法、是不是后台令牌（scope=admin）；
 * 2. 判断角色够不够（EDITOR 内容管理员 / ADMIN 超级管理员）；
 * 3. 前台用户升级成管理员后进后台的令牌，每次请求回查数据库，
 *    这样把角色改回去、或者禁用账号，旧令牌立刻失效。
 */
@Component
@RequiredArgsConstructor
public class AuthInterceptor implements HandlerInterceptor {

    private static final String BEARER_PREFIX = "Bearer ";

    private static final int LEVEL_USER = 0;
    private static final int LEVEL_EDITOR = 2;
    private static final int LEVEL_ADMIN = 3;

    private final JwtUtil jwtUtil;
    private final SysUserMapper userMapper;

    @Override
    public boolean preHandle(HttpServletRequest request, HttpServletResponse response, Object handler)
            throws IOException {
        // 浏览器跨域预检请求不带令牌，必须放行，否则前端所有请求都会失败
        if (HttpMethod.OPTIONS.matches(request.getMethod())) {
            return true;
        }

        String header = request.getHeader("Authorization");
        if (header == null || !header.startsWith(BEARER_PREFIX)) {
            write(response, 401, "请先登录");
            return false;
        }

        Claims claims;
        try {
            claims = jwtUtil.parse(header.substring(BEARER_PREFIX.length()));
        } catch (Exception e) {
            write(response, 401, "登录已过期，请重新登录");
            return false;
        }

        if (!"admin".equals(claims.get("scope", String.class))) {
            write(response, 401, "令牌类型不正确，请重新登录后台");
            return false;
        }

        Long id = Long.valueOf(claims.getSubject());
        String role = claims.get("role", String.class);
        String src = claims.get("src", String.class);
        String name = claims.get("username", String.class);

        if ("user".equals(src)) {
            // 前台账号升级的管理员：角色是"活"的，必须回查，改了就立刻生效
            SysUser user = userMapper.selectById(id);
            if (user == null) {
                write(response, 401, "账号不存在，请重新登录");
                return false;
            }
            if (user.getStatus() == null || user.getStatus() != 1) {
                write(response, 401, "该账号已被禁用");
                return false;
            }
            role = user.getRole();
            name = user.getUsername();
            if (level(role) < LEVEL_EDITOR) {
                write(response, 403, "后台权限已被收回，请联系超级管理员");
                return false;
            }
        } else {
            // 老版本令牌没有 role 字段，按超级管理员处理，保证升级后不掉线
            if (role == null || role.isBlank()) {
                role = "SUPER";
            }
        }

        request.setAttribute("adminId", id);
        request.setAttribute("adminName", name);
        request.setAttribute("adminRole", role);
        request.setAttribute("adminSrc", src == null ? "admin" : src);

        // 接口要求的最低角色：方法上的注解优先，其次看类上的注解
        String needRole = "EDITOR";
        if (handler instanceof HandlerMethod hm) {
            RequireRole rr = hm.getMethodAnnotation(RequireRole.class);
            if (rr == null) {
                rr = hm.getBeanType().getAnnotation(RequireRole.class);
            }
            if (rr != null && rr.value().length > 0) {
                needRole = rr.value()[0];
            }
        }
        if (level(role) < level(needRole)) {
            write(response, 403, "权限不足，该操作需要" + roleName(needRole));
            return false;
        }
        return true;
    }

    private static int level(String role) {
        if (role == null) {
            return LEVEL_USER;
        }
        return switch (role) {
            case "SUPER", "ADMIN" -> LEVEL_ADMIN;
            case "EDITOR" -> LEVEL_EDITOR;
            default -> LEVEL_USER;
        };
    }

    private static String roleName(String role) {
        return switch (role) {
            case "ADMIN", "SUPER" -> "超级管理员";
            case "EDITOR" -> "内容管理员";
            default -> "普通用户";
        };
    }

    /**
     * 这里 HTTP 状态码仍用 200，业务码放在 body 里。
     * 原因是前端 Axios 拦截器统一读 body.code，避免 401 触发浏览器弹窗或跨域报错。
     */
    private void write(HttpServletResponse response, int code, String msg) throws IOException {
        response.setStatus(HttpServletResponse.SC_OK);
        response.setContentType("application/json;charset=UTF-8");
        response.getWriter().write("{\"code\":" + code + ",\"msg\":\"" + msg + "\",\"data\":null}");
    }
}
