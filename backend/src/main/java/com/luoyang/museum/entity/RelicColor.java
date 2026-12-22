package com.luoyang.museum.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

/**
 * 文物主色，详情页以色块形式展示。
 */
@Data
@TableName("relic_color")
public class RelicColor {

    @TableId(type = IdType.AUTO)
    private Long id;

    private Long relicId;

    /** 色值，形如 #A8B5A0 */
    private String colorHex;

    /** 颜色名，如"青灰" */
    private String colorName;

    private Integer sortNo;
}
