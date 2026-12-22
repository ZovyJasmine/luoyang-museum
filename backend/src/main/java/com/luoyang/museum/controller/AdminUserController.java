package com.luoyang.museum.controller;

import com.luoyang.museum.annotation.RequireRole;
import com.luoyang.museum.common.PageResult;
import com.luoyang.museum.common.Result;
import com.luoyang.museum.service.AdminUserService;
import com.luoyang.museum.vo.AdminUserVO;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.Parameter;
import io.swagger.v3.oas.annotations.tags.Tag;
import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpHeaders;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PatchMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import java.nio.charset.StandardCharsets;
import java.util.List;
import java.util.Map;

/**
 * 后台用户管理。
 *
 * 整个控制器要求 ADMIN（超级管理员）：内容管理员只能管文物，不能动用户。
 * 删除是硬删除（含收藏、行为、验证码、登录失败记录），前端要二次确认。
 */
@Tag(name = "后台用户管理", description = "用户查询、角色分配、禁用、重置密码、备注与导出")
@RestController
@RequestMapping("/api/admin/users")
@RequiredArgsConstructor
@RequireRole("ADMIN")
public class AdminUserController {

    private final AdminUserService adminUserService;

    @Operation(summary = "用户列表", description = "支持关键词、角色、状态筛选")
    @GetMapping
    public Result<PageResult<AdminUserVO>> list(
            @RequestParam(defaultValue = "1") int page,
            @RequestParam(defaultValue = "10") int size,
            @RequestParam(required = false) String keyword,
            @RequestParam(required = false) String role,
            @RequestParam(required = false) Integer status) {
        return Result.ok(adminUserService.page(page, size, keyword, role, status));
    }

    @Operation(summary = "统计卡片")
    @GetMapping("/stats")
    public Result<Map<String, Object>> stats() {
        return Result.ok(adminUserService.stats());
    }

    @Operation(summary = "用户详情", description = "含收藏数、行为数、会话数、最近登录")
    @GetMapping("/{id}")
    public Result<Map<String, Object>> detail(@PathVariable Long id) {
        return Result.ok(adminUserService.detail(id));
    }

    @Operation(summary = "启用 / 禁用")
    @PatchMapping("/{id}/status")
    public Result<Void> updateStatus(@PathVariable Long id,
                                     @Parameter(description = "1-启用 0-禁用")
                                     @RequestParam Integer status) {
        adminUserService.updateStatus(id, status);
        return Result.ok();
    }

    @Operation(summary = "修改角色", description = "USER-普通用户 EDITOR-内容管理员 ADMIN-超级管理员")
    @PatchMapping("/{id}/role")
    public Result<Void> updateRole(@PathVariable Long id,
                                   @Parameter(description = "USER / EDITOR / ADMIN")
                                   @RequestParam String role) {
        adminUserService.updateRole(id, role);
        return Result.ok();
    }

    @Operation(summary = "修改资料与备注")
    @PatchMapping("/{id}/profile")
    public Result<Void> updateProfile(@PathVariable Long id,
                                      @RequestBody Map<String, String> body) {
        adminUserService.updateProfile(id, body.get("nickname"), body.get("email"), body.get("remark"));
        return Result.ok();
    }

    @Operation(summary = "批量启用 / 禁用")
    @PostMapping("/batch/status")
    public Result<Map<String, Object>> batchStatus(@RequestBody Map<String, Object> body) {
        @SuppressWarnings("unchecked")
        List<Object> raw = (List<Object>) body.getOrDefault("ids", List.of());
        List<Long> ids = raw.stream().map(o -> Long.valueOf(String.valueOf(o))).toList();
        Integer status = body.get("status") == null ? null : Integer.valueOf(String.valueOf(body.get("status")));
        int done = adminUserService.batchStatus(ids, status);
        return Result.ok(Map.of("done", done));
    }

    @Operation(summary = "重置密码", description = "返回新的随机密码，需转告用户")
    @PostMapping("/{id}/reset-password")
    public Result<Map<String, String>> resetPassword(@PathVariable Long id) {
        String pwd = adminUserService.resetPassword(id);
        return Result.ok(Map.of("password", pwd));
    }

    @Operation(summary = "删除用户", description = "硬删除，同时清理收藏、行为与登录记录")
    @DeleteMapping("/{id}")
    public Result<Void> delete(@PathVariable Long id) {
        adminUserService.delete(id);
        return Result.ok();
    }

    @Operation(summary = "导出 CSV", description = "按当前筛选条件导出，Excel 可直接打开")
    @GetMapping("/export")
    public ResponseEntity<byte[]> export(@RequestParam(required = false) String keyword,
                                         @RequestParam(required = false) String role,
                                         @RequestParam(required = false) Integer status) {
        // 带 BOM 头，Excel 打开中文才不会乱码
        String csv = "\uFEFF" + adminUserService.exportCsv(keyword, role, status);
        String filename = "users-" + java.time.LocalDate.now() + ".csv";
        return ResponseEntity.ok()
                .header(HttpHeaders.CONTENT_DISPOSITION, "attachment; filename=\"" + filename + "\"")
                .contentType(new MediaType("text", "csv", StandardCharsets.UTF_8))
                .body(csv.getBytes(StandardCharsets.UTF_8));
    }
}
