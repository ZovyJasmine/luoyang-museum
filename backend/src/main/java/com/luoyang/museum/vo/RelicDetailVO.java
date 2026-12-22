package com.luoyang.museum.vo;

import io.swagger.v3.oas.annotations.media.Schema;
import lombok.Data;

import java.util.List;

/**
 * 文物详情。
 * 结构与参考产品的详情页一一对应：
 * 名称 → 编号 / 分类 / 年代 / 颜色 → 相关推荐。
 */
@Data
@Schema(description = "文物详情")
public class RelicDetailVO {

    private Long id;

    private String name;
    @Schema(description = "文物编号")
    private String relicNo;

    private Long dynastyId;

    @Schema(description = "年代名称")
    private String dynastyName;

    private Long categoryId;

    @Schema(description = "文物分类名称")
    private String categoryName;


    private String sizeText;

    private String weightText;

    @Schema(description = "出土地 / 来源")
    private String provenance;

    @Schema(description = "出土地 ID，用于跳转地图")
    private Long siteId;

    @Schema(description = "出土地名称")
    private String siteName;

    @Schema(description = "出土地经度")
    private java.math.BigDecimal siteLng;

    @Schema(description = "出土地纬度")
    private java.math.BigDecimal siteLat;

    private String unearthedYear;

    @Schema(description = "文物级别：1-一级 2-二级 3-三级")
    private Integer level;

    @Schema(description = "级别名称，如 一级")
    private String levelName;

    @Schema(description = "现展展厅")
    private String hall;

    private String summary;

    @Schema(description = "详细介绍")
    private String description;

    private String coverUrl;

    @Schema(description = "语音讲解地址，可为空")
    private String audioUrl;

    private Integer viewCount;

    @Schema(description = "0-草稿 1-上架")
    private Integer status;

    @Schema(description = "图片列表，可为空")
    private List<RelicImageVO> images;

    @Schema(description = "主色列表，可为空")
    private List<RelicColorVO> colors;

    @Schema(description = "相关推荐")
    private List<RelicListVO> related;
}




