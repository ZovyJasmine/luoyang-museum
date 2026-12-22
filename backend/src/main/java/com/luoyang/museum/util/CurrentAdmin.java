package com.luoyang.museum.util;

import jakarta.servlet.http.HttpServletRequest;
import org.springframework.stereotype.Component;
import org.springframework.web.context.request.RequestAttributes;
import org.springframework.web.context.request.RequestContextHolder;
import org.springframework.web.context.request.ServletRequestAttributes;

/**
 * 从当前请求里取登录管理员信息。
 * AuthInterceptor 鉴权通过后会把 adminId/adminName/adminRole/adminSrc 放进 request。
 */
@Component
public class CurrentAdmin {

    public Long id() {
        Object v = attr("adminId");
        return v == null ? null : Long.valueOf(String.valueOf(v));
    }

    public String name() {
        Object v = attr("adminName");
        return v == null ? null : String.valueOf(v);
    }

    public String role() {
        Object v = attr("adminRole");
        return v == null ? null : String.valueOf(v);
    }

    /** admin-后台管理员表 user-前台用户升级 */
    public String src() {
        Object v = attr("adminSrc");
        return v == null ? "admin" : String.valueOf(v);
    }

    /** 当前登录人是否就是目标后台账号（防止管理员误删/禁用自己） */
    public boolean isSelf(Long adminId) {
        return adminId != null && "admin".equals(src()) && adminId.equals(id());
    }

    private Object attr(String key) {
        RequestAttributes ra = RequestContextHolder.getRequestAttributes();
        if (ra instanceof ServletRequestAttributes sra) {
            HttpServletRequest req = sra.getRequest();
            return req.getAttribute(key);
        }
        return null;
    }
}
