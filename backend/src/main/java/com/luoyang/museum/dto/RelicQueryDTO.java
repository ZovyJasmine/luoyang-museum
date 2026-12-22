package com.luoyang.museum.dto;

import io.swagger.v3.oas.annotations.media.Schema;
import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import lombok.Data;

/**
 * 文物列表查询参数。
 * 不传 page/size 时使用默认值 1 和 12。
 */
@Data
@Schema(description = "文物列表查询参数")
public class RelicQueryDTO {

    @Schema(description = "页码，从 1 开始", example = "1")
    @Min(value = 1, message = "页码不能小于 1")
    private Integer page = 1;

    @Schema(description = "每页条数，最大 100", example = "12")
    @Min(value = 1, message = "每页条数不能小于 1")
    @Max(value = 100, message = "每页条数不能大于 100")
    private Integer size = 12;

    @Schema(description = "年代 ID")
    private Long dynastyId;

    @Schema(description = "文物分类 ID")
    private Long categoryId;

    @Schema(description = "关键词，匹配名称 / 别名 / 简介")
    private String keyword;

    @Schema(description = "排序：default 默认 / hot 最热 / latest 最新", example = "default")
    private String sort = "default";
}

