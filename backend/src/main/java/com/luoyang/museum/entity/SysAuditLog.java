package com.luoyang.museum.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import com.fasterxml.jackson.annotation.JsonFormat;
import lombok.Data;

import java.time.LocalDateTime;

/** 后台操作审计日志：谁、什么时候、对什么、做了什么。 */
@Data
@TableName("sys_audit_log")
public class SysAuditLog {

    @TableId(type = IdType.AUTO)
    private Long id;

    private Long operatorId;

    private String operatorName;

    /** 操作人角色：SUPER/ADMIN/EDITOR */
    private String operatorRole;

    /** admin-后台账号 user-前台用户升级 */
    private String operatorSrc;

    /** 模块：登录/用户/文物/分类/管理员 */
    private String module;

    /** 动作：新增/修改/删除/禁用/重置密码... */
    private String action;

    /** 操作对象，例如 "用户 testuser（ID 3）" */
    private String target;

    private String detail;

    private String ip;

    @JsonFormat(pattern = "yyyy-MM-dd HH:mm:ss")
    private LocalDateTime createTime;
}
