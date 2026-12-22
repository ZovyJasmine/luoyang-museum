package com.luoyang.museum.controller;

import com.luoyang.museum.common.PageResult;
import com.luoyang.museum.common.Result;
import com.luoyang.museum.config.OpenApiConfig;
import com.luoyang.museum.dto.RelicSaveDTO;
import com.luoyang.museum.service.AdminRelicService;
import com.luoyang.museum.service.AuditService;
import com.luoyang.museum.vo.AdminRelicVO;
import com.luoyang.museum.vo.RelicDetailVO;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.Parameter;
import io.swagger.v3.oas.annotations.security.SecurityRequirement;
import io.swagger.v3.oas.annotations.tags.Tag;
import jakarta.validation.Valid;
import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import lombok.RequiredArgsConstructor;
import org.springframework.validation.annotation.Validated;
import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PatchMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.PutMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

/**
 * 后台文物管理接口。
 * 路径都在 /api/admin/** 下，会被 AuthInterceptor 统一校验 JWT。
 */
@Tag(name = "后台-文物管理", description = "文物的增删改查与上下架")
@Validated
@SecurityRequirement(name = OpenApiConfig.BEARER_SCHEME)
@RestController
@RequestMapping("/api/admin/relics")
@RequiredArgsConstructor
public class AdminRelicController {

    private final AdminRelicService adminRelicService;
    private final AuditService auditService;

    @Operation(summary = "文物管理列表", description = "包含草稿，可按状态筛选")
    @GetMapping
    public Result<PageResult<AdminRelicVO>> list(
            @RequestParam(required = false) String keyword,
            @Parameter(description = "0-草稿 1-上架，不传则查全部") @RequestParam(required = false) Integer status,
            @RequestParam(defaultValue = "1") @Min(1) int page,
            @RequestParam(defaultValue = "10") @Min(1) @Max(100) int size) {
        return Result.ok(adminRelicService.page(keyword, status, page, size));
    }

    @Operation(summary = "文物详情（后台编辑用，不增加浏览量）")
    @GetMapping("/{id}")
    public Result<RelicDetailVO> detail(@PathVariable Long id) {
        return Result.ok(adminRelicService.detail(id));
    }

    @Operation(summary = "新增文物")
    @PostMapping
    public Result<Long> create(@Valid @RequestBody RelicSaveDTO dto) {
        Long id = adminRelicService.create(dto);
        auditService.log("文物", "新增文物", "文物 " + dto.getName() + "（ID " + id + "）", null);
        return Result.ok(id);
    }

    @Operation(summary = "修改文物")
    @PutMapping("/{id}")
    public Result<Void> update(@PathVariable Long id, @Valid @RequestBody RelicSaveDTO dto) {
        adminRelicService.update(id, dto);
        auditService.log("文物", "修改文物", "文物 " + dto.getName() + "（ID " + id + "）", null);
        return Result.ok();
    }

    @Operation(summary = "删除文物", description = "逻辑删除，数据仍在库中")
    @DeleteMapping("/{id}")
    public Result<Void> delete(@PathVariable Long id) {
        adminRelicService.delete(id);
        auditService.log("文物", "删除文物", "文物 ID " + id, "逻辑删除");
        return Result.ok();
    }

    @Operation(summary = "上架 / 下架")
    @PatchMapping("/{id}/status")
    public Result<Void> updateStatus(@PathVariable Long id,
                                     @Parameter(description = "0-草稿 1-上架") @RequestParam Integer status) {
        adminRelicService.updateStatus(id, status);
        auditService.log("文物", status == 1 ? "上架" : "下架", "文物 ID " + id, null);
        return Result.ok();
    }
}

