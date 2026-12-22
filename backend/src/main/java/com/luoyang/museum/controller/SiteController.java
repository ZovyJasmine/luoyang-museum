package com.luoyang.museum.controller;

import com.luoyang.museum.common.Result;
import com.luoyang.museum.service.SiteService;
import com.luoyang.museum.vo.SiteVO;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.util.List;

/**
 * 出土地接口：文物地图页的数据来源。
 */
@Tag(name = "出土地", description = "地图标记点与该地出土文物")
@RestController
@RequestMapping("/api/sites")
@RequiredArgsConstructor
public class SiteController {

    private final SiteService siteService;

    @Operation(summary = "全部出土地", description = "一次返回所有地点及其文物，前端地图直接使用")
    @GetMapping
    public Result<List<SiteVO>> list() {
        return Result.ok(siteService.listAll());
    }

    @Operation(summary = "出土地详情")
    @GetMapping("/{id}")
    public Result<SiteVO> detail(@PathVariable Long id) {
        return Result.ok(siteService.detail(id));
    }
}
