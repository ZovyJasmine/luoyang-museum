package com.luoyang.museum.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.time.LocalDateTime;

/** 用户行为：浏览文物、搜索筛选、提问。 */
@Data
@TableName("user_behavior")
public class UserBehavior {

    @TableId(type = IdType.AUTO)
    private Long id;

    private Long userId;

    /** view-浏览 search-搜索/提问 */
    private String behaviorType;

    private Long relicId;

    private String keyword;

    private Long dynastyId;

    private Long categoryId;

    private LocalDateTime createTime;
}
