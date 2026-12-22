package com.luoyang.museum.controller;

import com.luoyang.museum.common.Result;
import com.luoyang.museum.dto.AdminLoginDTO;
import com.luoyang.museum.service.AdminAuthService;
import com.luoyang.museum.vo.AdminLoginVO;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@Tag(name = "后台-登录", description = "管理员登录，获取 JWT 令牌")
@RestController
@RequestMapping("/api/admin")
@RequiredArgsConstructor
public class AdminAuthController {

    private final AdminAuthService adminAuthService;

    @Operation(summary = "登录", description = "成功后返回 token，后续请求放在请求头 Authorization: Bearer {token}")
    @PostMapping("/login")
    public Result<AdminLoginVO> login(@Valid @RequestBody AdminLoginDTO dto) {
        return Result.ok(adminAuthService.login(dto));
    }
}

