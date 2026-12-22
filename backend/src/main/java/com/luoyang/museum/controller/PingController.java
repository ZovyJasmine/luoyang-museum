package com.luoyang.museum.controller;

import com.luoyang.museum.common.Result;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;
import java.util.LinkedHashMap;
import java.util.Map;

/**
 * 健康检查接口。
 * 不访问数据库，用来确认"服务本身"是否启动成功，方便和"数据库连不上"区分开。
 */
@Tag(name = "系统", description = "健康检查等基础接口")
@RestController
@RequestMapping("/api")
public class PingController {

    @Operation(summary = "健康检查", description = "返回服务状态与当前时间")
    @GetMapping("/ping")
    public Result<Map<String, Object>> ping() {
        Map<String, Object> data = new LinkedHashMap<>();
        data.put("status", "ok");
        data.put("service", "luoyang-museum");
        data.put("time", LocalDateTime.now().format(DateTimeFormatter.ofPattern("yyyy-MM-dd HH:mm:ss")));
        return Result.ok(data);
    }
}
