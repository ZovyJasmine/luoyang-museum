p = r"D:\毕业设计\backend\src\main\java\com\luoyang\museum\controller\AdminStatsController.java"
code = """package com.luoyang.museum.controller;

import com.baomidou.mybatisplus.core.toolkit.Wrappers;
import com.luoyang.museum.common.Result;
import com.luoyang.museum.entity.Relic;
import com.luoyang.museum.entity.SysUser;
import com.luoyang.museum.entity.UserFavorite;
import com.luoyang.museum.mapper.RelicMapper;
import com.luoyang.museum.mapper.SysUserMapper;
import com.luoyang.museum.mapper.UserFavoriteMapper;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.util.LinkedHashMap;
import java.util.Map;

/**
 * 后台数据看板。
 * 只返回聚合结果，具体图表由前端 ECharts 渲染。
 */
@Tag(name = "后台统计", description = "数据看板")
@RestController
@RequestMapping("/api/admin/stats")
@RequiredArgsConstructor
public class AdminStatsController {

    private final RelicMapper relicMapper;
    private final SysUserMapper userMapper;
    private final UserFavoriteMapper favoriteMapper;

    @Operation(summary = "看板数据")
    @GetMapping("/dashboard")
    public Result<Map<String, Object>> dashboard() {
        Map<String, Object> data = new LinkedHashMap<>();

        data.put("totalRelics", relicMapper.selectCount(
                Wrappers.<Relic>lambdaQuery().eq(Relic::getStatus, 1)));
        data.put("totalUsers", userMapper.selectCount(null));
        data.put("totalFavorites", favoriteMapper.selectCount(null));

        Long totalViews = 0L;
        for (Map<String, Object> row : relicMapper.selectTopRelics()) {
            Object v = row.get("value");
            if (v instanceof Number) {
                totalViews += ((Number) v).longValue();
            }
        }
        data.put("totalViews", totalViews);

        data.put("topRelics", relicMapper.selectTopRelics());
        data.put("categoryDist", relicMapper.selectCategoryDist());
        data.put("siteDist", relicMapper.selectSiteDist());
        data.put("visitTrend", relicMapper.selectVisitTrend());
        return Result.ok(data);
    }
}
"""
open(p, "w", encoding="utf-8", newline="").write(code)
print("AdminStatsController 已生成")