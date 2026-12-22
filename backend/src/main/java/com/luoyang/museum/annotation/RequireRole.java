package com.luoyang.museum.annotation;

import java.lang.annotation.ElementType;
import java.lang.annotation.Retention;
import java.lang.annotation.RetentionPolicy;
import java.lang.annotation.Target;

/**
 * 标注后台接口需要的最低角色。
 * 不标注时默认要求 EDITOR（内容管理员）及以上，避免新接口忘记加权限；
 * 用户管理等敏感接口标 ADMIN。
 */
@Target({ElementType.TYPE, ElementType.METHOD})
@Retention(RetentionPolicy.RUNTIME)
public @interface RequireRole {

    /** 允许的最低头衔，例如 {"ADMIN"} */
    String[] value() default {"EDITOR"};
}
