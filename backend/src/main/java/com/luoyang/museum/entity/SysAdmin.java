package com.luoyang.museum.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.time.LocalDateTime;

/**
 * 后台管理员。
 * password 存的是 BCrypt 密文，不能存明文。
 */
@Data
@TableName("sys_admin")
public class SysAdmin {

    @TableId(type = IdType.AUTO)
    private Long id;

    private String username;

    private String password;

    private String nickname;

    /** SUPER-超级管理员（全部权限） EDITOR-内容管理员（不能管用户） */
    private String role;

    /** 1-启用 0-禁用 */
    private Integer status;

    private LocalDateTime lastLoginTime;

    private Integer loginCount;

    private LocalDateTime createTime;
}
