package com.luoyang.museum.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.time.LocalDateTime;

/** 智能体的一条消息。speaker：user / assistant。 */
@Data
@TableName("chat_message")
public class ChatMessage {

    @TableId(type = IdType.AUTO)
    private Long id;

    private Long sessionId;

    private String speaker;

    private String content;

    /** 识别出的意图，用户消息为空 */
    private String intent;

    /** 本轮检索条件 JSON，供下一轮指代复用 */
    private String conditions;

    private LocalDateTime createTime;
}
