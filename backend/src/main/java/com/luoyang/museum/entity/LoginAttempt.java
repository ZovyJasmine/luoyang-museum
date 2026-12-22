package com.luoyang.museum.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.time.LocalDateTime;

/** 登录失败记录：同一用户名连续失败 5 次锁定 60 秒。 */
@Data
@TableName("login_attempt")
public class LoginAttempt {

    @TableId(type = IdType.AUTO)
    private Long id;

    /** 用户名（attemptType=username 时）或 IP */
    private String identifier;

    private String attemptType;

    private Integer failCount;

    private LocalDateTime lockUntil;

    private LocalDateTime updateTime;
}
