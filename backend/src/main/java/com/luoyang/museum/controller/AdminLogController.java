package com.luoyang.museum.controller;

import com.luoyang.museum.annotation.RequireRole;
import com.luoyang.museum.common.PageResult;
import com.luoyang.museum.common.Result;
import com.luoyang.museum.entity.SysAuditLog;
import com.luoyang.museum.service.AuditService;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import java.util.Map;

/** 操作审计日志：只读，不允许修改和删除，保证可追溯。 */
@Tag(name = "后台-操作日志", description = "谁在什么时候改了什么")
@RestController
@RequestMapping("/api/admin/logs")
@RequiredArgsConstructor
@RequireRole("ADMIN")
public class AdminLogController {

    private final AuditService auditService;

    @Operation(summary = "日志列表", description = "支持模块、关键词、日期范围筛选")
    @GetMapping
    public Result<PageResult<SysAuditLog>> list(
            @RequestParam(defaultValue = "1") int page,
            @RequestParam(defaultValue = "20") int size,
            @RequestParam(required = false) String module,
            @RequestParam(required = false) String keyword,
            @RequestParam(required = false) String start,
            @RequestParam(required = false) String end) {
        return Result.ok(auditService.page(page, size, module, keyword, start, end));
    }

    @Operation(summary = "日志概览")
    @GetMapping("/overview")
    public Result<Map<String, Object>> overview() {
        return Result.ok(auditService.overview());
    }
}
