p = r"D:\毕业设计\backend\src\main\java\com\luoyang\museum\controller\AdminUserController.java"
code = """package com.luoyang.museum.controller;

import com.luoyang.museum.common.PageResult;
import com.luoyang.museum.common.Result;
import com.luoyang.museum.service.AdminUserService;
import com.luoyang.museum.vo.AdminUserVO;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.Parameter;
import io.swagger.v3.oas.annotations.tags.Tag;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PatchMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import java.util.Map;

/**
 * 后台用户管理。
 * 注意：删除是硬删除（含收藏、验证码、登录失败记录），前端要二次确认。
 */
@Tag(name = "后台用户管理", description = "前台用户的查询、禁用、重置密码与删除")
@RestController
@RequestMapping("/api/admin/users")
@RequiredArgsConstructor
public class AdminUserController {

    private final AdminUserService adminUserService;

    @Operation(summary = "用户列表")
    @GetMapping
    public Result<PageResult<AdminUserVO>> list(
            @RequestParam(defaultValue = "1") int page,
            @RequestParam(defaultValue = "10") int size,
            @RequestParam(required = false) String keyword) {
        return Result.ok(adminUserService.page(page, size, keyword));
    }

    @Operation(summary = "启用 / 禁用")
    @PatchMapping("/{id}/status")
    public Result<Void> updateStatus(@PathVariable Long id,
                                     @Parameter(description = "1-启用 0-禁用")
                                     @RequestParam Integer status) {
        adminUserService.updateStatus(id, status);
        return Result.ok();
    }

    @Operation(summary = "重置密码", description = "返回新的随机密码，需转告用户")
    @PostMapping("/{id}/reset-password")
    public Result<Map<String, String>> resetPassword(@PathVariable Long id) {
        String pwd = adminUserService.resetPassword(id);
        return Result.ok(Map.of("password", pwd));
    }

    @Operation(summary = "删除用户", description = "硬删除，同时清理收藏与登录记录")
    @DeleteMapping("/{id}")
    public Result<Void> delete(@PathVariable Long id) {
        adminUserService.delete(id);
        return Result.ok();
    }
}
"""
open(p, "w", encoding="utf-8", newline="").write(code)
print("AdminUserController 已生成")