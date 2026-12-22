package com.luoyang.museum.service.impl;

import com.baomidou.mybatisplus.core.toolkit.Wrappers;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.luoyang.museum.common.BizException;
import com.luoyang.museum.common.PageResult;
import com.luoyang.museum.dto.RelicSaveDTO;
import com.luoyang.museum.entity.Relic;
import com.luoyang.museum.entity.RelicColor;
import com.luoyang.museum.entity.RelicImage;
import com.luoyang.museum.mapper.RelicColorMapper;
import com.luoyang.museum.mapper.RelicImageMapper;
import com.luoyang.museum.mapper.RelicMapper;
import com.luoyang.museum.service.AdminRelicService;
import com.luoyang.museum.vo.AdminRelicVO;
import com.luoyang.museum.vo.RelicColorVO;
import com.luoyang.museum.vo.RelicDetailVO;
import com.luoyang.museum.vo.RelicImageVO;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.util.StringUtils;

import java.util.List;
import java.util.regex.Pattern;

@Service
@RequiredArgsConstructor
public class AdminRelicServiceImpl implements AdminRelicService {

    /** 色值必须是 #RRGGBB，否则前端色块会渲染成空白 */
    private static final Pattern HEX_PATTERN = Pattern.compile("^#[0-9A-Fa-f]{6}$");

    private final RelicMapper relicMapper;
    private final RelicImageMapper relicImageMapper;
    private final RelicColorMapper relicColorMapper;

    @Override
    public PageResult<AdminRelicVO> page(String keyword, Integer status, int page, int size) {
        String kw = StringUtils.hasText(keyword) ? keyword.trim() : null;
        Page<AdminRelicVO> mpPage = new Page<>(Math.max(1, page), Math.min(100, Math.max(1, size)));
        return PageResult.of(relicMapper.selectAdminRelicPage(mpPage, kw, status));
    }

    @Override
    public RelicDetailVO detail(Long id) {
        RelicDetailVO vo = relicMapper.selectRelicDetail(id);
        if (vo == null) {
            throw new BizException(404, "文物不存在");
        }
        // 后台预览不增加浏览量，所以没有复用前台 detail()
        vo.setImages(relicImageMapper.selectList(Wrappers.<RelicImage>lambdaQuery()
                        .eq(RelicImage::getRelicId, id)
                        .orderByAsc(RelicImage::getSortNo))
                .stream().map(this::toImageVO).toList());
        vo.setColors(relicColorMapper.selectList(Wrappers.<RelicColor>lambdaQuery()
                        .eq(RelicColor::getRelicId, id)
                        .orderByAsc(RelicColor::getSortNo))
                .stream().map(this::toColorVO).toList());
        return vo;
    }

    @Override
    @Transactional(rollbackFor = Exception.class)
    public Long create(RelicSaveDTO dto) {
        checkRelicNoUnique(dto.getRelicNo(), null);

        Relic relic = new Relic();
        copyProperties(dto, relic);
        relic.setViewCount(0);
        relicMapper.insert(relic);

        saveImages(relic.getId(), dto.getImageUrls());
        saveColors(relic.getId(), dto.getColors());
        return relic.getId();
    }

    @Override
    @Transactional(rollbackFor = Exception.class)
    public void update(Long id, RelicSaveDTO dto) {
        Relic relic = relicMapper.selectById(id);
        if (relic == null) {
            throw new BizException(404, "文物不存在");
        }
        checkRelicNoUnique(dto.getRelicNo(), id);

        copyProperties(dto, relic);
        relicMapper.updateById(relic);

        // MyBatis-Plus 默认策略会跳过值为 null 的字段，
        // 导致"把级别/展厅清空"这个动作写不进数据库。
        // 这里用 UpdateWrapper 显式把 null 写回去。
        relicMapper.update(null, Wrappers.<Relic>lambdaUpdate()
                .eq(Relic::getId, id)
                .set(dto.getLevel() == null, Relic::getLevel, null)
                .set(dto.getHall() == null, Relic::getHall, null));

        // 图片和颜色采用"全量替换"：先删旧数据再按提交的顺序重建，
        // 这样前端不用关心是新增还是删除，逻辑最简单
        relicImageMapper.delete(Wrappers.<RelicImage>lambdaQuery().eq(RelicImage::getRelicId, id));
        relicColorMapper.delete(Wrappers.<RelicColor>lambdaQuery().eq(RelicColor::getRelicId, id));
        saveImages(id, dto.getImageUrls());
        saveColors(id, dto.getColors());
    }

    @Override
    @Transactional(rollbackFor = Exception.class)
    public void delete(Long id) {
        if (relicMapper.selectById(id) == null) {
            throw new BizException(404, "文物不存在");
        }
        // @TableLogic 会把这条 delete 语句改写为 UPDATE relic SET deleted = 1
        relicMapper.deleteById(id);
    }

    @Override
    public void updateStatus(Long id, Integer status) {
        if (status == null || (status != 0 && status != 1)) {
            throw new BizException(400, "状态只能是 0（草稿）或 1（上架）");
        }
        if (relicMapper.selectById(id) == null) {
            throw new BizException(404, "文物不存在");
        }
        Relic update = new Relic();
        update.setId(id);
        update.setStatus(status);
        relicMapper.updateById(update);
    }

    private void checkRelicNoUnique(String relicNo, Long excludeId) {
        Long count = relicMapper.selectCount(Wrappers.<Relic>lambdaQuery()
                .eq(Relic::getRelicNo, relicNo)
                .ne(excludeId != null, Relic::getId, excludeId));
        if (count != null && count > 0) {
            throw new BizException(400, "文物编号 " + relicNo + " 已存在");
        }
    }

    private void copyProperties(RelicSaveDTO dto, Relic relic) {
        relic.setName(dto.getName().trim());
        relic.setRelicNo(dto.getRelicNo().trim());
        relic.setDynastyId(dto.getDynastyId());
        relic.setCategoryId(dto.getCategoryId());
        relic.setSizeText(dto.getSizeText());
        relic.setWeightText(dto.getWeightText());
        relic.setProvenance(dto.getProvenance());
        relic.setUnearthedYear(dto.getUnearthedYear());
        relic.setLevel(dto.getLevel());
        relic.setHall(dto.getHall());
        relic.setSummary(dto.getSummary());
        relic.setDescription(dto.getDescription());
        relic.setCoverUrl(dto.getCoverUrl());
        relic.setStatus(dto.getStatus() == null ? 1 : dto.getStatus());
        relic.setIsFeatured(dto.getIsFeatured() == null ? 0 : dto.getIsFeatured());
        relic.setSortNo(dto.getSortNo() == null ? 0 : dto.getSortNo());
    }

    private void saveImages(Long relicId, List<String> urls) {
        if (urls == null || urls.isEmpty()) {
            return;
        }
        int sortNo = 0;
        for (String url : urls) {
            if (!StringUtils.hasText(url)) {
                continue;
            }
            RelicImage image = new RelicImage();
            image.setRelicId(relicId);
            image.setUrl(url.trim());
            image.setSortNo(sortNo++);
            relicImageMapper.insert(image);
        }
    }

    private void saveColors(Long relicId, List<RelicSaveDTO.ColorItem> colors) {
        if (colors == null || colors.isEmpty()) {
            return;
        }
        int sortNo = 0;
        for (RelicSaveDTO.ColorItem item : colors) {
            if (item == null || !StringUtils.hasText(item.getColorHex())) {
                continue;
            }
            String hex = item.getColorHex().trim().toUpperCase();
            if (!HEX_PATTERN.matcher(hex).matches()) {
                throw new BizException(400, "颜色值格式不正确：" + hex + "，应为 #RRGGBB");
            }
            RelicColor color = new RelicColor();
            color.setRelicId(relicId);
            color.setColorHex(hex);
            color.setColorName(item.getColorName());
            color.setSortNo(sortNo++);
            relicColorMapper.insert(color);
        }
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




