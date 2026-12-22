package com.luoyang.museum.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.time.LocalDateTime;

/**
 * 文物分类字典。
 * 朝代和文物分类共用这张表，用 type 字段区分：
 * dynasty = 朝代，category = 文物分类。
 */
@Data
@TableName("relic_category")
public class RelicCategory {

    @TableId(type = IdType.AUTO)
    private Long id;

    private String type;

    private String name;

    private Integer sortNo;
    private LocalDateTime createTime;
}


