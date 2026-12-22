package com.luoyang.museum.dto;

import io.swagger.v3.oas.annotations.media.Schema;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Size;
import lombok.Data;

import java.util.ArrayList;
import java.util.List;

/**
 * 新增 / 修改文物时提交的数据。
 * 图片和颜色随文物一起提交，后端做"全量替换"，避免前端还要单独调增删接口。
 */
@Data
@Schema(description = "文物保存参数")
public class RelicSaveDTO {

    @Schema(description = "文物名称")
    @NotBlank(message = "文物名称不能为空")
    @Size(max = 100, message = "名称不能超过 100 字")
    private String name;
    @Schema(description = "文物编号（馆藏号或平台编号），不能重复")
    @NotBlank(message = "文物编号不能为空")
    @Size(max = 50, message = "编号不能超过 50 字")
    private String relicNo;

    @Schema(description = "年代 ID")
    @NotNull(message = "请选择年代")
    private Long dynastyId;

    @Schema(description = "文物分类 ID")
    @NotNull(message = "请选择文物分类")
    private Long categoryId;


    private String sizeText;

    private String weightText;

    private String provenance;

    private String unearthedYear;

    @Schema(description = "文物级别：1-一级 2-二级 3-三级，不传表示未定级")
    @Min(value = 1, message = "文物级别只能是 1、2、3")
    @Max(value = 3, message = "文物级别只能是 1、2、3")
    private Integer level;

    @Schema(description = "现展展厅")
    @Size(max = 100, message = "展厅名称不能超过 100 字")
    private String hall;

    @Size(max = 500, message = "简介不能超过 500 字")
    private String summary;

    private String description;

    @Schema(description = "封面图地址")
    private String coverUrl;

    @Schema(description = "0-草稿 1-上架")
    private Integer status = 1;

    @Schema(description = "0-普通 1-首页精选")
    private Integer isFeatured = 0;

    private Integer sortNo = 0;

    @Schema(description = "图片地址列表")
    private List<String> imageUrls = new ArrayList<>();

    @Schema(description = "主色列表")
    private List<ColorItem> colors = new ArrayList<>();

    @Data
    @Schema(description = "主色项")
    public static class ColorItem {

        @Schema(description = "色值，如 #A8B5A0", example = "#A8B5A0")
        private String colorHex;

        @Schema(description = "颜色名", example = "青灰")
        private String colorName;
    }
}




