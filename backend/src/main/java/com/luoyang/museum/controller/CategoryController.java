package com.luoyang.museum.controller;

import com.luoyang.museum.common.Result;
import com.luoyang.museum.service.CategoryService;
import com.luoyang.museum.vo.CategoryVO;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.Parameter;
import io.swagger.v3.oas.annotations.tags.Tag;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import java.util.List;

/**
 * 分类接口：前端筛选栏的数据来源。
 */
@Tag(name = "分类", description = "朝代与文物分类")
@RestController
@RequestMapping("/api/categories")
@RequiredArgsConstructor
public class CategoryController {

    private final CategoryService categoryService;

    @Operation(summary = "分类列表", description = "type 传 dynasty 或 category，不传则返回全部")
    @GetMapping
    public Result<List<CategoryVO>> list(
            @Parameter(description = "dynasty-朝代 / category-文物分类")
            @RequestParam(required = false) String type) {
        return Result.ok(categoryService.list(type));
    }
}

