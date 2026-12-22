package com.luoyang.museum.vo;

import com.fasterxml.jackson.annotation.JsonFormat;
import io.swagger.v3.oas.annotations.media.Schema;
import lombok.Data;

import java.time.LocalDateTime;

/** 后台用户管理列表项。 */
@Data
@Schema(description = "后台用户列表项")
public class AdminUserVO {

    private Long id;

    private String username;

    private String nickname;

    private String email;

    @Schema(description = "角色：USER / EDITOR / ADMIN")
    private String role;

    @Schema(description = "管理员备注")
    private String remark;

    @Schema(description = "1-正常 0-禁用")
    private Integer status;

    @Schema(description = "收藏数量")
    private Integer favoriteCount;

    @Schema(description = "行为记录条数（浏览/收藏/搜索）")
    private Integer behaviorCount;

    @Schema(description = "累计登录次数")
    private Integer loginCount;

    @JsonFormat(pattern = "yyyy-MM-dd HH:mm:ss")
    private LocalDateTime createTime;

    @JsonFormat(pattern = "yyyy-MM-dd HH:mm:ss")
    private LocalDateTime lastLoginTime;
}
