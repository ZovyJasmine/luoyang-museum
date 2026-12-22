package com.luoyang.museum.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.time.LocalDateTime;

/** 前台用户。密码用 BCrypt 存储，不复用后台管理员表。 */
@Data
@TableName("sys_user")
public class SysUser {

    @TableId(type = IdType.AUTO)
    private Long id;

    private String username;

    private String password;

    private String nickname;

    private String email;

    /** 角色：USER-普通用户 EDITOR-内容管理员 ADMIN-超级管理员 */
    private String role;

    /** 管理员给该账号留的备注，方便说明"为什么给他这个角色" */
    private String remark;

    /** 最近一次登录时间，用户管理列表用于判断账号是否活跃 */
    private LocalDateTime lastLoginTime;

    /** 累计登录次数 */
    private Integer loginCount;

    private String avatar;

    /** 1-正常 0-禁用 */
    private Integer status;

    /** 令牌版本：改密码后 +1，旧令牌立即失效 */
    private Integer tokenVersion;

    private LocalDateTime createTime;

    private LocalDateTime updateTime;
}
