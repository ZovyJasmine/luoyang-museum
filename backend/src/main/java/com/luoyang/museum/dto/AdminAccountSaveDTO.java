package com.luoyang.museum.dto;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Size;
import lombok.Data;

/** 新增/编辑后台账号的入参。 */
@Data
public class AdminAccountSaveDTO {

    @NotBlank(message = "登录账号不能为空")
    @Size(min = 3, max = 50, message = "登录账号长度需在 3-50 之间")
    private String username;

    /** 新增时必填；编辑时不传表示不改密码 */
    @Size(min = 6, max = 32, message = "密码长度需在 6-32 之间")
    private String password;

    @Size(max = 50, message = "昵称不能超过 50 个字符")
    private String nickname;

    /** SUPER / EDITOR */
    private String role;

    /** 1-启用 0-禁用 */
    private Integer status;
}
