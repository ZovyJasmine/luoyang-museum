import os
B = r"D:\毕业设计\backend\src\main\java\com\luoyang\museum"
def w(rel, s):
    p = os.path.join(B, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w", encoding="utf-8", newline="").write(s)

w(r"entity\SysUser.java", """package com.luoyang.museum.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.time.LocalDateTime;

/** 前台用户。密码用 BCrypt 存储，不复用后台管理员表。 */
@Data
@TableName("sys_user")
public class SysUser {

    @TableId(type = IdType.AUTO)
    private Long id;

    private String username;

    private String password;

    private String nickname;

    private String avatar;

    /** 1-正常 0-禁用 */
    private Integer status;

    private LocalDateTime createTime;

    private LocalDateTime updateTime;
}
""")

w(r"entity\UserFavorite.java", """package com.luoyang.museum.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.time.LocalDateTime;

/** 用户收藏的文物。 */
@Data
@TableName("user_favorite")
public class UserFavorite {

    @TableId(type = IdType.AUTO)
    private Long id;

    private Long userId;

    private Long relicId;

    private LocalDateTime createTime;
}
""")

w(r"mapper\SysUserMapper.java", """package com.luoyang.museum.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.luoyang.museum.entity.SysUser;

public interface SysUserMapper extends BaseMapper<SysUser> {
}
""")

w(r"mapper\UserFavoriteMapper.java", """package com.luoyang.museum.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.luoyang.museum.entity.UserFavorite;

public interface UserFavoriteMapper extends BaseMapper<UserFavorite> {
}
""")

w(r"dto\UserRegisterDTO.java", """package com.luoyang.museum.dto;

import io.swagger.v3.oas.annotations.media.Schema;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Pattern;
import jakarta.validation.constraints.Size;
import lombok.Data;

@Data
@Schema(description = "用户注册参数")
public class UserRegisterDTO {

    @NotBlank(message = "用户名不能为空")
    @Size(min = 3, max = 20, message = "用户名长度需在 3-20 位")
    @Pattern(regexp = "^[a-zA-Z0-9_]+$", message = "用户名只能包含字母、数字和下划线")
    private String username;

    @NotBlank(message = "密码不能为空")
    @Size(min = 6, max = 32, message = "密码长度需在 6-32 位")
    private String password;

    @Size(max = 20, message = "昵称不能超过 20 字")
    private String nickname;
}
""")

w(r"dto\UserLoginDTO.java", """package com.luoyang.museum.dto;

import io.swagger.v3.oas.annotations.media.Schema;
import jakarta.validation.constraints.NotBlank;
import lombok.Data;

@Data
@Schema(description = "用户登录参数")
public class UserLoginDTO {

    @NotBlank(message = "用户名不能为空")
    private String username;

    @NotBlank(message = "密码不能为空")
    private String password;
}
""")

w(r"vo\UserVO.java", """package com.luoyang.museum.vo;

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
""")

w(r"vo\UserLoginVO.java", """package com.luoyang.museum.vo;

import io.swagger.v3.oas.annotations.media.Schema;
import lombok.Data;

@Data
@Schema(description = "用户登录结果")
public class UserLoginVO {

    @Schema(description = "访问令牌，请求时放在 Authorization: Bearer xxx")
    private String token;

    private String username;

    private String nickname;
}
""")
print("entity / mapper / dto / vo 已生成")