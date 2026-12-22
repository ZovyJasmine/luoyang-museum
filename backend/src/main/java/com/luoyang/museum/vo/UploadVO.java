package com.luoyang.museum.vo;

import io.swagger.v3.oas.annotations.media.Schema;
import lombok.Data;

@Data
@Schema(description = "上传结果")
public class UploadVO {

    @Schema(description = "可直接访问的相对地址，如 /uploads/2026/11/xxx.jpg")
    private String url;

    @Schema(description = "原始文件名")
    private String originalName;

    @Schema(description = "文件大小（字节）")
    private Long size;
}
