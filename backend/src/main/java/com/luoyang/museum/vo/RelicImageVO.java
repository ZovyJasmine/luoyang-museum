package com.luoyang.museum.vo;

import io.swagger.v3.oas.annotations.media.Schema;
import lombok.Data;

@Data
@Schema(description = "文物图片")
public class RelicImageVO {

    private Long id;

    @Schema(description = "图片地址")
    private String url;

    @Schema(description = "图片说明，如 正面 / 纹饰细节")
    private String caption;
}
