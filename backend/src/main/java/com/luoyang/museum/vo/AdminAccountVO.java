package com.luoyang.museum.vo;

import com.fasterxml.jackson.annotation.JsonFormat;
import io.swagger.v3.oas.annotations.media.Schema;
import lombok.Data;

import java.time.LocalDateTime;

/** 后台管理员账号列表项。密码永远不返回。 */
@Data
@Schema(description = "后台管理员账号")
public class AdminAccountVO {

    private Long id;

    private String username;

    private String nickname;

    @Schema(description = "SUPER-超级管理员 EDITOR-内容管理员")
    private String role;

    @Schema(description = "1-启用 0-禁用")
    private Integer status;

    private Integer loginCount;

    @JsonFormat(pattern = "yyyy-MM-dd HH:mm:ss")
    private LocalDateTime lastLoginTime;

    @JsonFormat(pattern = "yyyy-MM-dd HH:mm:ss")
    private LocalDateTime createTime;
}
