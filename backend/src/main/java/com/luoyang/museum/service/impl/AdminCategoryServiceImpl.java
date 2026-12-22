package com.luoyang.museum.service.impl;

import com.baomidou.mybatisplus.core.toolkit.Wrappers;
import com.luoyang.museum.common.BizException;
import com.luoyang.museum.dto.CategorySaveDTO;
import com.luoyang.museum.entity.Relic;
import com.luoyang.museum.entity.RelicCategory;
import com.luoyang.museum.mapper.RelicCategoryMapper;
import com.luoyang.museum.mapper.RelicMapper;
import com.luoyang.museum.service.AdminCategoryService;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

@Service
@RequiredArgsConstructor
public class AdminCategoryServiceImpl implements AdminCategoryService {

    private final RelicCategoryMapper categoryMapper;
    private final RelicMapper relicMapper;

    @Override
    public Long create(CategorySaveDTO dto) {
        checkDuplicate(dto.getType(), dto.getName(), null);

        RelicCategory category = new RelicCategory();
        category.setType(dto.getType());
        category.setName(dto.getName().trim());
        category.setSortNo(dto.getSortNo() == null ? 0 : dto.getSortNo());
        categoryMapper.insert(category);
        return category.getId();
    }

    @Override
    public void update(Long id, CategorySaveDTO dto) {
        RelicCategory category = categoryMapper.selectById(id);
        if (category == null) {
            throw new BizException(404, "分类不存在");
        }
        checkDuplicate(dto.getType(), dto.getName(), id);

        category.setType(dto.getType());
        category.setName(dto.getName().trim());
        category.setSortNo(dto.getSortNo() == null ? 0 : dto.getSortNo());
        categoryMapper.updateById(category);
    }

    @Override
    @Transactional(rollbackFor = Exception.class)
    public void delete(Long id) {
        RelicCategory category = categoryMapper.selectById(id);
        if (category == null) {
            throw new BizException(404, "分类不存在");
        }

        // 外键没有加数据库约束，所以必须在业务层拦截，
        // 否则删掉分类后文物会指向不存在的朝代/文物分类，页面上显示空白
        Long used = relicMapper.selectCount(Wrappers.<Relic>lambdaQuery()
                .and(w -> w.eq(Relic::getDynastyId, id).or().eq(Relic::getCategoryId, id)));
        if (used != null && used > 0) {
            throw new BizException(400, "该分类下还有 " + used + " 件文物，请先移走再删除");
        }

        categoryMapper.deleteById(id);
    }

    private void checkDuplicate(String type, String name, Long excludeId) {
        Long count = categoryMapper.selectCount(Wrappers.<RelicCategory>lambdaQuery()
                .eq(RelicCategory::getType, type)
                .eq(RelicCategory::getName, name.trim())
                .ne(excludeId != null, RelicCategory::getId, excludeId));
        if (count != null && count > 0) {
            throw new BizException(400, "同维度下已存在分类：" + name);
        }
    }
}


