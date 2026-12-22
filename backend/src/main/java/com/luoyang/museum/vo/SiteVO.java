package com.luoyang.museum.vo;

import io.swagger.v3.oas.annotations.media.Schema;
import lombok.Data;

import java.math.BigDecimal;
import java.util.List;

/**
 * 出土地（地图标记点）。items 为该地点出土的上架文物。
 */
@Data
@Schema(description = "出土地")
public class SiteVO {

    private Long id;

    @Schema(description = "地点名称")
    private String name;

    @Schema(description = "经度")
    private BigDecimal lng;

    @Schema(description = "纬度")
    private BigDecimal lat;

    @Schema(description = "位置精度：exact/village/approx/unknown")
    private String precision;

    @Schema(description = "该地出土文物数量")
    private Integer relicCount;

    @Schema(description = "该地出土文物列表")
    private List<RelicListVO> items;
}
