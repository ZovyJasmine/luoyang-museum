package com.luoyang.museum.dto;

import io.swagger.v3.oas.annotations.media.Schema;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Pattern;
import lombok.Data;

@Data
@Schema(description = "分类保存参数")
public class CategorySaveDTO {

    @Schema(description = "dynasty-朝代 / category-文物分类")
    @NotBlank(message = "分类维度不能为空")
    @Pattern(regexp = "dynasty|category", message = "分类维度只能是 dynasty 或 category")
    private String type;

    @Schema(description = "分类名称")
    @NotBlank(message = "分类名称不能为空")
    private String name;

    private Integer sortNo = 0;
}


