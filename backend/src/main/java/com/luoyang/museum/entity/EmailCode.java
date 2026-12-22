package com.luoyang.museum.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.time.LocalDateTime;

/** 邮箱验证码：重置密码用，10 分钟有效、一次性。 */
@Data
@TableName("email_code")
public class EmailCode {

    @TableId(type = IdType.AUTO)
    private Long id;

    private String username;

    private String email;

    private String code;

    private String scene;

    private LocalDateTime expireTime;

    private Integer used;

    private LocalDateTime createTime;
}
