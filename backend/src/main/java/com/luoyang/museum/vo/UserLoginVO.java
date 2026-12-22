package com.luoyang.museum.vo;

import io.swagger.v3.oas.annotations.media.Schema;
import lombok.Data;

@Data
@Schema(description = "用户登录结果")
public class UserLoginVO {

    @Schema(description = "用户ID")
    private Long id;

    @Schema(description = "访问令牌，请求时放在 Authorization: Bearer xxx")
    private String token;

    private String username;

    private String nickname;
}
