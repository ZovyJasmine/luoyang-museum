# -*- coding: utf-8 -*-
import os
B = r'D:\毕业设计\backend\src\main\java\com\luoyang\museum'
def w(rel, s):
    p = os.path.join(B, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, 'w', encoding='utf-8', newline='').write(s)
    print('写入', rel)

w(r'entity\RelicSite.java', '''package com.luoyang.museum.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.math.BigDecimal;
import java.time.LocalDateTime;

/**
 * 文物出土地。地图功能按此表聚合文物。
 * precision 取值：exact-遗址/兴趣点，village-村庄街道，approx-大致位置，unknown-出土地不详。
 */
@Data
@TableName("relic_site")
public class RelicSite {

    @TableId(type = IdType.AUTO)
    private Long id;

    /** 地点名称，如「洛阳北窑庞家沟」 */
    private String name;

    /** 经度（高德坐标系 GCJ-02） */
    private BigDecimal lng;

    /** 纬度（高德坐标系 GCJ-02） */
    private BigDecimal lat;

    /** 位置精度 */
    private String precision;

    private Integer sortNo;

    private LocalDateTime createTime;
}
''')

w(r'mapper\RelicSiteMapper.java', '''package com.luoyang.museum.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.luoyang.museum.entity.RelicSite;

/**
 * 出土地数据访问接口，单表增删改查由 BaseMapper 提供。
 */
public interface RelicSiteMapper extends BaseMapper<RelicSite> {
}
''')

w(r'vo\SiteVO.java', '''package com.luoyang.museum.vo;

import io.swagger.v3.oas.annotations.media.Schema;
import lombok.Data;

import java.math.BigDecimal;
import java.util.List;

/**
 * 出土地（地图标记点）。items 为该地点出土的上架文物。
 */
@Data
@Schema(description = "出土地")
public class SiteVO {

    private Long id;

    @Schema(description = "地点名称")
    private String name;

    @Schema(description = "经度")
    private BigDecimal lng;

    @Schema(description = "纬度")
    private BigDecimal lat;

    @Schema(description = "位置精度：exact/village/approx/unknown")
    private String precision;

    @Schema(description = "该地出土文物数量")
    private Integer relicCount;

    @Schema(description = "该地出土文物列表")
    private List<RelicListVO> items;
}
''')

w(r'service\SiteService.java', '''package com.luoyang.museum.service;

import com.luoyang.museum.vo.SiteVO;

import java.util.List;

/**
 * 出土地服务：给地图页提供「地点 + 该地文物」的聚合数据。
 */
public interface SiteService {

    /** 全部出土地，已按展示顺序排好，并带上各自出土的文物 */
    List<SiteVO> listAll();

    /** 单个出土地 */
    SiteVO detail(Long id);
}
''')

w(r'service\impl\SiteServiceImpl.java', '''package com.luoyang.museum.service.impl;

import com.baomidou.mybatisplus.core.toolkit.Wrappers;
import com.luoyang.museum.common.BizException;
import com.luoyang.museum.entity.RelicSite;
import com.luoyang.museum.mapper.RelicMapper;
import com.luoyang.museum.mapper.RelicSiteMapper;
import com.luoyang.museum.service.SiteService;
import com.luoyang.museum.vo.RelicListVO;
import com.luoyang.museum.vo.SiteVO;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;

import java.util.List;
import java.util.Map;
import java.util.stream.Collectors;

@Service
@RequiredArgsConstructor
public class SiteServiceImpl implements SiteService {

    private final RelicSiteMapper relicSiteMapper;
    private final RelicMapper relicMapper;

    @Override
    public List<SiteVO> listAll() {
        List<RelicSite> sites = relicSiteMapper.selectList(
                Wrappers.<RelicSite>lambdaQuery().orderByAsc(RelicSite::getSortNo));

        // 数据量很小（63 件），一次取出后在内存里按 site_id 分组，避免 N+1 查询
        Map<Long, List<RelicListVO>> grouped = relicMapper.selectMapItems().stream()
                .filter(item -> item.getSiteId() != null)
                .collect(Collectors.groupingBy(RelicListVO::getSiteId));

        return sites.stream().map(site -> {
            SiteVO vo = new SiteVO();
            vo.setId(site.getId());
            vo.setName(site.getName());
            vo.setLng(site.getLng());
            vo.setLat(site.getLat());
            vo.setPrecision(site.getPrecision());
            List<RelicListVO> items = grouped.getOrDefault(site.getId(), List.of());
            vo.setItems(items);
            vo.setRelicCount(items.size());
            return vo;
        }).toList();
    }

    @Override
    public SiteVO detail(Long id) {
        return listAll().stream()
                .filter(site -> site.getId().equals(id))
                .findFirst()
                .orElseThrow(() -> new BizException(404, "出土地不存在"));
    }
}
''')

w(r'controller\SiteController.java', '''package com.luoyang.museum.controller;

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
''')

# ---- 修改已有文件 ----
p = os.path.join(B, r'vo\RelicListVO.java')
s = open(p, encoding='utf-8').read()
if 'siteId' not in s:
    s = s.replace('''    @Schema(description = "级别名称，如 一级")
    private String levelName;''', '''    @Schema(description = "级别名称，如 一级")
    private String levelName;

    @Schema(description = "出土地 ID，地图功能使用")
    private Long siteId;''')
    open(p, 'w', encoding='utf-8', newline='').write(s); print('RelicListVO 已加 siteId')

p = os.path.join(B, r'vo\RelicDetailVO.java')
s = open(p, encoding='utf-8').read()
if 'siteName' not in s:
    s = s.replace('''    @Schema(description = "出土地 / 来源")
    private String provenance;''', '''    @Schema(description = "出土地 / 来源")
    private String provenance;

    @Schema(description = "出土地 ID，用于跳转地图")
    private Long siteId;

    @Schema(description = "出土地名称")
    private String siteName;

    @Schema(description = "出土地经度")
    private java.math.BigDecimal siteLng;

    @Schema(description = "出土地纬度")
    private java.math.BigDecimal siteLat;''')
    open(p, 'w', encoding='utf-8', newline='').write(s); print('RelicDetailVO 已加出土地字段')

p = os.path.join(B, r'mapper\RelicMapper.java')
s = open(p, encoding='utf-8').read()
if 'selectMapItems' not in s:
    s = s.replace('''    /** 浏览量 +1，用数据库自增避免并发覆盖 */''', '''    /** 地图用：一次取出所有上架文物的卡片字段 + 出土地 ID */
    List<RelicListVO> selectMapItems();

    /** 浏览量 +1，用数据库自增避免并发覆盖 */''')
    open(p, 'w', encoding='utf-8', newline='').write(s); print('RelicMapper 已加 selectMapItems')