package com.luoyang.museum.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.time.LocalDateTime;

/** 智能体会话，按浏览器生成的 sessionKey 归并。 */
@Data
@TableName("chat_session")
public class ChatSession {

    @TableId(type = IdType.AUTO)
    private Long id;

    private String sessionKey;

    /** 关联的前台用户，匿名会话为 null */
    private Long userId;

    private LocalDateTime createTime;

    private LocalDateTime updateTime;
}
