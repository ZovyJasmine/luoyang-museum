package com.luoyang.museum.controller;

import com.luoyang.museum.common.PageResult;
import com.luoyang.museum.common.Result;
import com.luoyang.museum.dto.RelicQueryDTO;
import com.luoyang.museum.service.RelicService;
import com.luoyang.museum.vo.RelicDetailVO;
import com.luoyang.museum.vo.RelicListVO;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.Parameter;
import io.swagger.v3.oas.annotations.tags.Tag;
import jakarta.validation.Valid;
import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import lombok.RequiredArgsConstructor;
import org.springframework.validation.annotation.Validated;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import java.util.List;

/**
 * 文物公开接口，网页端无需登录即可访问。
 */
@Tag(name = "文物", description = "文物列表、详情、相关推荐")
@Validated
@RestController
@RequestMapping("/api/relics")
@RequiredArgsConstructor
public class RelicController {

    private final RelicService relicService;

    @Operation(summary = "文物列表",
            description = "支持分页、按朝代/文物分类筛选、关键词搜索、排序")
    @GetMapping
    public Result<PageResult<RelicListVO>> list(@Valid RelicQueryDTO query) {
        return Result.ok(relicService.page(query));
    }

    @Operation(summary = "每日一物", description = "同一天内返回同一件文物")
    @GetMapping("/daily")
    public Result<RelicDetailVO> daily() {
        return Result.ok(relicService.daily());
    }

    @Operation(summary = "首页精选")
    @GetMapping("/featured")
    public Result<List<RelicListVO>> featured(
            @Parameter(description = "返回条数") @RequestParam(defaultValue = "6") @Min(1) @Max(20) int limit) {
        return Result.ok(relicService.featured(limit));
    }

    @Operation(summary = "文物详情", description = "每次调用浏览量 +1")
    @GetMapping("/{id}")
    public Result<RelicDetailVO> detail(@PathVariable Long id) {
        return Result.ok(relicService.detail(id));
    }

    @Operation(summary = "相关推荐", description = "同分类优先，其次同朝代")
    @GetMapping("/{id}/related")
    public Result<List<RelicListVO>> related(
            @PathVariable Long id,
            @RequestParam(defaultValue = "4") @Min(1) @Max(20) int limit) {
        return Result.ok(relicService.related(id, limit));
    }
}

