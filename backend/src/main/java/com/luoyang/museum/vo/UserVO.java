package com.luoyang.museum.vo;

import io.swagger.v3.oas.annotations.media.Schema;
import lombok.Data;

@Data
@Schema(description = "当前登录用户")
public class UserVO {

    private Long id;

    private String username;

    private String nickname;

    @Schema(description = "收藏数量")
    private Long favoriteCount;
}
