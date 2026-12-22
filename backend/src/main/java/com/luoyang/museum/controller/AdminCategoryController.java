package com.luoyang.museum.controller;

import com.luoyang.museum.common.Result;
import com.luoyang.museum.config.OpenApiConfig;
import com.luoyang.museum.dto.CategorySaveDTO;
import com.luoyang.museum.service.AdminCategoryService;
import com.luoyang.museum.service.AuditService;
import com.luoyang.museum.service.CategoryService;
import com.luoyang.museum.vo.CategoryVO;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.security.SecurityRequirement;
import io.swagger.v3.oas.annotations.tags.Tag;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.PutMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import java.util.List;

@Tag(name = "后台-分类管理", description = "朝代与文物分类的增删改查")
@SecurityRequirement(name = OpenApiConfig.BEARER_SCHEME)
@RestController
@RequestMapping("/api/admin/categories")
@RequiredArgsConstructor
public class AdminCategoryController {

    private final CategoryService categoryService;
    private final AdminCategoryService adminCategoryService;
    private final AuditService auditService;

    @Operation(summary = "分类列表")
    @GetMapping
    public Result<List<CategoryVO>> list(@RequestParam(required = false) String type) {
        return Result.ok(categoryService.list(type));
    }

    @Operation(summary = "新增分类")
    @PostMapping
    public Result<Long> create(@Valid @RequestBody CategorySaveDTO dto) {
        Long id = adminCategoryService.create(dto);
        auditService.log("分类", "新增分类", "分类 " + dto.getName() + "（ID " + id + "）", "类型 " + dto.getType());
        return Result.ok(id);
    }

    @Operation(summary = "修改分类")
    @PutMapping("/{id}")
    public Result<Void> update(@PathVariable Long id, @Valid @RequestBody CategorySaveDTO dto) {
        adminCategoryService.update(id, dto);
        auditService.log("分类", "修改分类", "分类 " + dto.getName() + "（ID " + id + "）", "类型 " + dto.getType());
        return Result.ok();
    }

    @Operation(summary = "删除分类", description = "分类下还有文物时会被拒绝")
    @DeleteMapping("/{id}")
    public Result<Void> delete(@PathVariable Long id) {
        adminCategoryService.delete(id);
        auditService.log("分类", "删除分类", "分类 ID " + id, null);
        return Result.ok();
    }
}


