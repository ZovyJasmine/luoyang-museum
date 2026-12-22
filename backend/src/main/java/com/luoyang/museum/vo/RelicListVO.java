package com.luoyang.museum.vo;

import io.swagger.v3.oas.annotations.media.Schema;
import lombok.Data;

/**
 * 文物列表项（卡片展示用）。
 * 只包含列表需要的字段，不返回长文本 description，减少传输量。
 */
@Data
@Schema(description = "文物列表项")
public class RelicListVO {

    @Schema(description = "文物 ID")
    private Long id;

    @Schema(description = "文物名称")
    private String name;

    @Schema(description = "文物编号")
    private String relicNo;

    @Schema(description = "年代名称")
    private String dynastyName;

    @Schema(description = "文物分类名称")
    private String categoryName;

    @Schema(description = "一句话简介")
    private String summary;

    @Schema(description = "封面图")
    private String coverUrl;

    @Schema(description = "浏览量")
    private Integer viewCount;

    @Schema(description = "文物级别：1-一级 2-二级 3-三级")
    private Integer level;

    @Schema(description = "级别名称，如 一级")
    private String levelName;

    @Schema(description = "出土年份")
    private String unearthedYear;

    @Schema(description = "出土地 / 来源")
    private String provenance;

    @Schema(description = "分类 ID，推荐排序使用")
    private Long categoryId;

    @Schema(description = "朝代 ID")
    private Long dynastyId;

    @Schema(description = "出土地 ID，地图功能使用")
    private Long siteId;
}



