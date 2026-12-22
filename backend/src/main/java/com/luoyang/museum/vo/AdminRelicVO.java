package com.luoyang.museum.vo;

import io.swagger.v3.oas.annotations.media.Schema;
import lombok.Data;
import lombok.EqualsAndHashCode;

import java.time.LocalDateTime;

/**
 * 后台文物列表项：比前台多返回状态、推荐标记、排序号等管理字段。
 */
@Data
@EqualsAndHashCode(callSuper = true)
@Schema(description = "后台文物列表项")
public class AdminRelicVO extends RelicListVO {

    @Schema(description = "0-草稿 1-上架")
    private Integer status;

    @Schema(description = "0-普通 1-首页精选")
    private Integer isFeatured;

    private Integer sortNo;

    @Schema(description = "现展展厅")
    private String hall;

    private LocalDateTime createTime;

    private LocalDateTime updateTime;
}

