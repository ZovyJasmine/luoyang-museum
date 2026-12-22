import os
B = r"D:\毕业设计\backend\src\main\java\com\luoyang\museum"

# VO
open(os.path.join(B, r"vo\AdminUserVO.java"), "w", encoding="utf-8", newline="").write("""package com.luoyang.museum.vo;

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

    @Schema(description = "1-正常 0-禁用")
    private Integer status;

    @Schema(description = "收藏数量")
    private Integer favoriteCount;

    private LocalDateTime createTime;
}
""")
print("AdminUserVO 已生成")

# Mapper 方法
p = os.path.join(B, r"mapper\SysUserMapper.java")
s = open(p, encoding="utf-8").read()
if "selectAdminUserPage" not in s:
    s = s.replace("import com.baomidou.mybatisplus.core.mapper.BaseMapper;",
                  "import com.baomidou.mybatisplus.core.mapper.BaseMapper;" + chr(10) +
                  "import com.baomidou.mybatisplus.core.metadata.IPage;" + chr(10) +
                  "import com.baomidou.mybatisplus.extension.plugins.pagination.Page;" + chr(10) +
                  "import com.luoyang.museum.vo.AdminUserVO;" + chr(10) +
                  "import org.apache.ibatis.annotations.Param;", 1)
    s = s.replace("public interface SysUserMapper extends BaseMapper<SysUser> {",
                  "public interface SysUserMapper extends BaseMapper<SysUser> {" + chr(10) + chr(10) +
                  "    /** 后台用户列表：带收藏数量，支持用户名/昵称/邮箱搜索 */" + chr(10) +
                  "    IPage<AdminUserVO> selectAdminUserPage(Page<AdminUserVO> page, @Param(\"keyword\") String keyword);", 1)
    open(p, "w", encoding="utf-8", newline="").write(s)
    print("SysUserMapper 已加方法")