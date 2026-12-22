package com.luoyang.museum.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableLogic;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.time.LocalDateTime;

/**
 * 文物主表。
 * 注意：deleted 字段加了 @TableLogic，MyBatis-Plus 会自动把 deleteById
 * 转成 UPDATE ... SET deleted = 1，并在所有查询后追加 deleted = 0。
 */
@Data
@TableName("relic")
public class Relic {

    @TableId(type = IdType.AUTO)
    private Long id;

    /** 文物名称 */
    private String name;

    /** 文物编号（馆藏号或平台编号），唯一 */
    private String relicNo;

    /** 年代，关联 relic_category.id（type = dynasty） */
    private Long dynastyId;

    /** 文物分类，关联 relic_category.id（type = category） */
    private Long categoryId;


    private String sizeText;

    private String weightText;

    /** 出土地 / 来源 */
    private String provenance;

    private String unearthedYear;

    /** 文物级别：1-一级 2-二级 3-三级，null 表示未定级 */
    private Integer level;

    /** 现展展厅，如"二层唐三彩厅" */
    private String hall;

    /** 一句话简介，列表卡片用 */
    private String summary;

    /** 详细介绍 */
    private String description;

    private String coverUrl;

    /** 语音讲解地址，如 /uploads/audio/1.mp3 */
    private String audioUrl;

    /** 0-草稿 1-上架 */
    private Integer status;

    /** 0-普通 1-首页精选 */
    private Integer isFeatured;

    private Integer viewCount;

    private Integer sortNo;

    private LocalDateTime createTime;

    private LocalDateTime updateTime;

    /** 逻辑删除标记，1 表示已删除 */
    @TableLogic
    private Integer deleted;
}




