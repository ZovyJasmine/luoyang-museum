package com.luoyang.museum.service.impl;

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
            vo.setPrecision(site.getAccuracy());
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
