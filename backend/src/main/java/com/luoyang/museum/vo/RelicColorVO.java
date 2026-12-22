package com.luoyang.museum.vo;

import io.swagger.v3.oas.annotations.media.Schema;
import lombok.Data;

@Data
@Schema(description = "文物主色")
public class RelicColorVO {

    @Schema(description = "色值，如 #A8B5A0")
    private String colorHex;

    @Schema(description = "颜色名，如 青灰")
    private String colorName;
}
