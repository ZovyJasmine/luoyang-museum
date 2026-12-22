package com.luoyang.museum.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

/**
 * 文物图片，一件文物可以有多张。
 */
@Data
@TableName("relic_image")
public class RelicImage {

    @TableId(type = IdType.AUTO)
    private Long id;

    private Long relicId;

    private String url;

    private String caption;

    private Integer sortNo;
}
