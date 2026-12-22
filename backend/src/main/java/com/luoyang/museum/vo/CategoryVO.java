package com.luoyang.museum.vo;

import io.swagger.v3.oas.annotations.media.Schema;
import lombok.Data;

@Data
@Schema(description = "分类")
public class CategoryVO {

    private Long id;

    @Schema(description = "dynasty-朝代 / category-文物分类")
    private String type;

    @Schema(description = "分类名称")
    private String name;

    private Integer sortNo;
}

