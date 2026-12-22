package com.luoyang.museum.service.impl;

import com.baomidou.mybatisplus.core.toolkit.Wrappers;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.luoyang.museum.common.BizException;
import com.luoyang.museum.common.PageResult;
import com.luoyang.museum.dto.RelicQueryDTO;
import com.luoyang.museum.entity.DailyRelic;
import com.luoyang.museum.entity.Relic;
import com.luoyang.museum.entity.RelicColor;
import com.luoyang.museum.entity.RelicImage;
import com.luoyang.museum.mapper.DailyRelicMapper;
import com.luoyang.museum.mapper.RelicColorMapper;
import com.luoyang.museum.mapper.RelicImageMapper;
import com.luoyang.museum.mapper.RelicMapper;
import com.luoyang.museum.service.RelicService;
import com.luoyang.museum.vo.RelicColorVO;
import com.luoyang.museum.vo.RelicDetailVO;
import com.luoyang.museum.vo.RelicImageVO;
import com.luoyang.museum.vo.RelicListVO;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;

import java.time.LocalDate;
import java.util.List;

@Service
@RequiredArgsConstructor
public class RelicServiceImpl implements RelicService {

    private final RelicMapper relicMapper;
    private final RelicImageMapper relicImageMapper;
    private final RelicColorMapper relicColorMapper;
    private final DailyRelicMapper dailyRelicMapper;

    @Override
    public PageResult<RelicListVO> page(RelicQueryDTO query) {
        int page = query.getPage() == null ? 1 : Math.max(1, query.getPage());
        int size = query.getSize() == null ? 12 : Math.min(100, Math.max(1, query.getSize()));

        // 用户从搜索框复制关键词时常带首尾空格，不去掉会搜不到结果
        if (query.getKeyword() != null) {
            query.setKeyword(query.getKeyword().trim());
        }

        Page<RelicListVO> mpPage = new Page<>(page, size);
        return PageResult.of(relicMapper.selectRelicPage(mpPage, query));
    }

    @Override
    public RelicDetailVO detail(Long id) {
        RelicDetailVO vo = relicMapper.selectRelicDetail(id);
        if (vo == null) {
            throw new BizException(404, "文物不存在或已删除");
        }

        // 用 SQL 自增而不是"查出来 +1 再写回"，避免并发访问时计数被覆盖
        relicMapper.incrementViewCount(id);
        relicMapper.recordVisit(id);
        vo.setViewCount(vo.getViewCount() == null ? 1 : vo.getViewCount() + 1);

        vo.setImages(relicImageMapper.selectList(Wrappers.<RelicImage>lambdaQuery()
                        .eq(RelicImage::getRelicId, id)
                        .orderByAsc(RelicImage::getSortNo))
                .stream().map(this::toImageVO).toList());

        vo.setColors(relicColorMapper.selectList(Wrappers.<RelicColor>lambdaQuery()
                        .eq(RelicColor::getRelicId, id)
                        .orderByAsc(RelicColor::getSortNo))
                .stream().map(this::toColorVO).toList());

        vo.setRelated(related(id, 4));
        return vo;
    }

    @Override
    public List<RelicListVO> related(Long id, int limit) {
        Relic relic = relicMapper.selectById(id);
        if (relic == null) {
            throw new BizException(404, "文物不存在或已删除");
        }
        return relicMapper.selectRelated(id, relic.getDynastyId(), relic.getCategoryId(), limit);
    }

    @Override
    public RelicDetailVO daily() {
        LocalDate today = LocalDate.now();

        // 1) 当天已锁定，且文物仍上架：直接返回，不再受上架总数变化影响
        DailyRelic locked = dailyRelicMapper.selectById(today);
        if (locked != null) {
            Relic relic = relicMapper.selectById(locked.getRelicId());
            if (relic != null && Integer.valueOf(1).equals(relic.getStatus())) {
                return detail(relic.getId());
            }
        }

        // 2) 未锁定，或锁定的那件已下架 / 删除：重新挑一件并锁定
        List<Relic> pool = relicMapper.selectList(Wrappers.<Relic>lambdaQuery()
                .eq(Relic::getStatus, 1)
                .orderByAsc(Relic::getId));
        if (pool.isEmpty()) {
            return null;
        }

        // 用日期做种子挑一件，保证首次选定是"随机但可复现"的
        long seed = today.toEpochDay();
        int idx = (int) Math.floorMod(seed * 2654435761L, pool.size());
        Long chosenId = pool.get(idx).getId();

        // 先删后插，避免日期主键做 update 时的兼容问题
        dailyRelicMapper.deleteById(today);
        DailyRelic record = new DailyRelic();
        record.setStatDate(today);
        record.setRelicId(chosenId);
        dailyRelicMapper.insert(record);

        return detail(chosenId);
    }

    @Override
    public List<RelicListVO> featured(int limit) {
        return relicMapper.selectFeatured(limit <= 0 ? 6 : limit);
    }

    private RelicImageVO toImageVO(RelicImage image) {
        RelicImageVO vo = new RelicImageVO();
        vo.setId(image.getId());
        vo.setUrl(image.getUrl());
        vo.setCaption(image.getCaption());
        return vo;
    }

    private RelicColorVO toColorVO(RelicColor color) {
        RelicColorVO vo = new RelicColorVO();
        vo.setColorHex(color.getColorHex());
        vo.setColorName(color.getColorName());
        return vo;
    }
}
