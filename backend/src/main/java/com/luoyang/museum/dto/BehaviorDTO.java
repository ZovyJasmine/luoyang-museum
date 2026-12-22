package com.luoyang.museum.dto;

import io.swagger.v3.oas.annotations.media.Schema;
import jakarta.validation.constraints.NotBlank;
import lombok.Data;

@Data
@Schema(description = "用户行为埋点参数")
public class BehaviorDTO {

    @NotBlank(message = "行为类型不能为空")
    @Schema(description = "view-浏览 search-搜索/提问")
    private String type;

    private Long relicId;

    private String keyword;

    private Long dynastyId;

    private Long categoryId;
}
