package com.luoyang.museum.controller;

import com.luoyang.museum.common.PageResult;
import com.luoyang.museum.dto.BehaviorDTO;
import com.luoyang.museum.common.Result;
import com.luoyang.museum.dto.ResetPasswordDTO;
import com.luoyang.museum.dto.UserLoginDTO;
import com.luoyang.museum.dto.UserRegisterDTO;
import com.luoyang.museum.service.FavoriteService;
import com.luoyang.museum.service.RecommendService;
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

import java.util.List;
import java.util.Map;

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
    private final RecommendService recommendService;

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


    @Operation(summary = "发送重置密码验证码")
    @PostMapping("/forgot/send-code")
    public Result<Map<String, String>> sendResetCode(@RequestBody Map<String, String> body) {
        String username = body.getOrDefault("username", "").trim();
        if (username.isEmpty()) {
            throw new com.luoyang.museum.common.BizException(400, "请输入用户名");
        }
        String masked = userAuthService.sendResetCode(username);
        return Result.ok(Map.of("email", masked));
    }

    @Operation(summary = "用验证码重置密码")
    @PostMapping("/forgot/reset")
    public Result<Void> resetPassword(@Valid @RequestBody ResetPasswordDTO dto) {
        userAuthService.resetPassword(dto.getUsername().trim(), dto.getCode(), dto.getNewPassword());
        return Result.ok();
    }


    @Operation(summary = "记录行为", description = "浏览 / 搜索筛选埋点")
    @PostMapping("/behavior")
    public Result<Void> behavior(@RequestAttribute("userId") Long userId,
                                 @Valid @RequestBody BehaviorDTO dto) {
        recommendService.record(userId, dto);
        return Result.ok();
    }

    @Operation(summary = "猜你喜欢", description = "按行为偏好推荐未看过的文物")
    @GetMapping("/recommend")
    public Result<List<RelicListVO>> recommend(@RequestAttribute("userId") Long userId,
                                               @RequestParam(defaultValue = "6") int limit) {
        return Result.ok(recommendService.recommend(userId, limit));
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
