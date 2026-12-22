package com.luoyang.museum.vo;

import io.swagger.v3.oas.annotations.media.Schema;
import lombok.Data;

@Data
@Schema(description = "登录结果")
public class AdminLoginVO {

    @Schema(description = "访问令牌，后续请求放在 Authorization: Bearer xxx")
    private String token;

    private String username;

    private String nickname;

    @Schema(description = "角色：SUPER/ADMIN/EDITOR")
    private String role;

    @Schema(description = "账号来源：admin-后台管理员 user-前台用户升级")
    private String source;
}
