import os
B = r"D:\毕业设计\backend\src\main\java\com\luoyang\museum"

p = os.path.join(B, r"controller\UserController.java")
open(p, "w", encoding="utf-8", newline="").write("""package com.luoyang.museum.controller;

import com.luoyang.museum.common.PageResult;
import com.luoyang.museum.common.Result;
import com.luoyang.museum.dto.UserLoginDTO;
import com.luoyang.museum.dto.UserRegisterDTO;
import com.luoyang.museum.service.FavoriteService;
import com.luoyang.museum.service.UserAuthService;
import com.luoyang.museum.vo.RelicListVO;
import com.luoyang.museum.vo.UserLoginVO;
import com.luoyang.museum.vo.UserVO;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestAttribute;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

/**
 * 前台用户接口：注册、登录、个人信息、收藏。
 * 除注册和登录外，都由 UserAuthInterceptor 校验 user 令牌。
 */
@Tag(name = "用户", description = "前台用户与收藏")
@RestController
@RequestMapping("/api/user")
@RequiredArgsConstructor
public class UserController {

    private final UserAuthService userAuthService;
    private final FavoriteService favoriteService;

    @Operation(summary = "注册")
    @PostMapping("/register")
    public Result<UserLoginVO> register(@Valid @RequestBody UserRegisterDTO dto) {
        return Result.ok(userAuthService.register(dto));
    }

    @Operation(summary = "登录")
    @PostMapping("/login")
    public Result<UserLoginVO> login(@Valid @RequestBody UserLoginDTO dto) {
        return Result.ok(userAuthService.login(dto));
    }

    @Operation(summary = "当前用户信息")
    @GetMapping("/profile")
    public Result<UserVO> profile(@RequestAttribute("userId") Long userId) {
        return Result.ok(userAuthService.profile(userId));
    }

    @Operation(summary = "我的收藏")
    @GetMapping("/favorites")
    public Result<PageResult<RelicListVO>> favorites(@RequestAttribute("userId") Long userId,
                                                     @RequestParam(defaultValue = "1") int page,
                                                     @RequestParam(defaultValue = "12") int size) {
        return Result.ok(favoriteService.page(userId, page, size));
    }

    @Operation(summary = "收藏文物")
    @PostMapping("/favorites/{relicId}")
    public Result<Void> addFavorite(@RequestAttribute("userId") Long userId,
                                    @PathVariable Long relicId) {
        favoriteService.add(userId, relicId);
        return Result.ok();
    }

    @Operation(summary = "取消收藏")
    @DeleteMapping("/favorites/{relicId}")
    public Result<Void> removeFavorite(@RequestAttribute("userId") Long userId,
                                       @PathVariable Long relicId) {
        favoriteService.remove(userId, relicId);
        return Result.ok();
    }

    @Operation(summary = "是否已收藏")
    @GetMapping("/favorites/{relicId}/exists")
    public Result<Boolean> exists(@RequestAttribute("userId") Long userId,
                                  @PathVariable Long relicId) {
        return Result.ok(favoriteService.exists(userId, relicId));
    }
}
""")
print("UserController 已生成")

# RelicMapper 加方法
p = os.path.join(B, r"mapper\RelicMapper.java")
s = open(p, encoding="utf-8").read()
if "selectFavoritePage" not in s:
    s = s.replace("    /** 地图用：一次取出所有上架文物的卡片字段 + 出土地 ID */",
                  "    /** 我的收藏：按收藏时间倒序分页 */\n"
                  "    IPage<RelicListVO> selectFavoritePage(Page<RelicListVO> page, @Param(\"userId\") Long userId);\n\n"
                  "    /** 地图用：一次取出所有上架文物的卡片字段 + 出土地 ID */", 1)
    open(p, "w", encoding="utf-8", newline="").write(s)
    print("RelicMapper 已加 selectFavoritePage")

# XML
p = r"D:\毕业设计\backend\src\main\resources\mapper\RelicMapper.xml"
s = open(p, encoding="utf-8").read()
if "selectFavoritePage" not in s:
    block = '''    <!-- 我的收藏：按收藏时间倒序 -->
    <select id="selectFavoritePage" resultType="com.luoyang.museum.vo.RelicListVO">
        SELECT r.id, r.name, r.relic_no, r.summary, r.cover_url, r.view_count,
               r.level, r.site_id, r.provenance,
               CASE r.level WHEN 1 THEN '一级' WHEN 2 THEN '二级' WHEN 3 THEN '三级' END AS level_name,
               d.name AS dynasty_name, c.name AS category_name
        FROM user_favorite f
        JOIN relic r ON r.id = f.relic_id
        LEFT JOIN relic_category d ON d.id = r.dynasty_id
        LEFT JOIN relic_category c ON c.id = r.category_id
        WHERE f.user_id = #{userId} AND r.deleted = 0
        ORDER BY f.create_time DESC, f.id DESC
    </select>

'''
    marker = "    <!-- 地图用：所有上架文物的卡片字段 + 出土地 ID，前端按 site_id 聚合 -->"
    assert marker in s
    s = s.replace(marker, block + marker, 1)
    open(p, "w", encoding="utf-8", newline="").write(s)
    print("RelicMapper.xml 已加收藏分页 SQL")

# WebMvcConfig 注册用户拦截器
p = os.path.join(B, r"config\WebMvcConfig.java")
s = open(p, encoding="utf-8").read()
if "userAuthInterceptor" not in s:
    s = s.replace("    private final AuthInterceptor authInterceptor;",
                  "    private final AuthInterceptor authInterceptor;\n    private final UserAuthInterceptor userAuthInterceptor;", 1)
    s = s.replace("""        registry.addInterceptor(authInterceptor)
                .addPathPatterns("/api/admin/**")
                .excludePathPatterns("/api/admin/login");""",
                  """        registry.addInterceptor(authInterceptor)
                .addPathPatterns("/api/admin/**")
                .excludePathPatterns("/api/admin/login");

        registry.addInterceptor(userAuthInterceptor)
                .addPathPatterns("/api/user/**")
                .excludePathPatterns("/api/user/login", "/api/user/register");""", 1)
    open(p, "w", encoding="utf-8", newline="").write(s)
    print("WebMvcConfig 已注册用户拦截器")