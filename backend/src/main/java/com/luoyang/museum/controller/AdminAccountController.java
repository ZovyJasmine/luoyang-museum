package com.luoyang.museum.controller;

import com.luoyang.museum.annotation.RequireRole;
import com.luoyang.museum.common.PageResult;
import com.luoyang.museum.common.Result;
import com.luoyang.museum.dto.AdminAccountSaveDTO;
import com.luoyang.museum.service.AdminAccountService;
import com.luoyang.museum.service.AuditService;
import com.luoyang.museum.vo.AdminAccountVO;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PatchMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import java.util.Map;

/** 后台管理员账号管理：只有超级管理员能增删改。 */
@Tag(name = "后台-管理员账号", description = "后台账号的增删改查与密码重置")
@RestController
@RequestMapping("/api/admin/accounts")
@RequiredArgsConstructor
@RequireRole("ADMIN")
public class AdminAccountController {

    private final AdminAccountService accountService;
    private final AuditService auditService;

    @Operation(summary = "账号列表")
    @GetMapping
    public Result<PageResult<AdminAccountVO>> list(
            @RequestParam(defaultValue = "1") int page,
            @RequestParam(defaultValue = "10") int size,
            @RequestParam(required = false) String keyword) {
        return Result.ok(accountService.page(page, size, keyword));
    }

    @Operation(summary = "新增账号")
    @PostMapping
    public Result<Long> create(@Valid @RequestBody AdminAccountSaveDTO dto) {
        Long id = accountService.create(dto);
        auditService.log("管理员", "新增账号", "账号 " + dto.getUsername() + "（ID " + id + "）",
                "角色 " + dto.getRole());
        return Result.ok(id);
    }

    @Operation(summary = "修改账号", description = "可改昵称、角色、状态；密码留空表示不修改")
    @PatchMapping("/{id}")
    public Result<Void> update(@PathVariable Long id, @Valid @RequestBody AdminAccountSaveDTO dto) {
        accountService.update(id, dto);
        auditService.log("管理员", "修改账号", "账号 ID " + id,
                "角色 " + dto.getRole() + "，状态 " + dto.getStatus());
        return Result.ok();
    }

    @Operation(summary = "重置密码")
    @PostMapping("/{id}/reset-password")
    public Result<Map<String, String>> resetPassword(@PathVariable Long id) {
        String pwd = accountService.resetPassword(id);
        auditService.log("管理员", "重置密码", "账号 ID " + id, null);
        return Result.ok(Map.of("password", pwd));
    }

    @Operation(summary = "删除账号")
    @DeleteMapping("/{id}")
    public Result<Void> delete(@PathVariable Long id) {
        accountService.delete(id);
        auditService.log("管理员", "删除账号", "账号 ID " + id, null);
        return Result.ok();
    }
}
