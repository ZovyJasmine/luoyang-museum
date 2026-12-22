package com.luoyang.museum.service.impl;

import com.baomidou.mybatisplus.core.toolkit.Wrappers;
import com.luoyang.museum.entity.RelicCategory;
import com.luoyang.museum.mapper.RelicCategoryMapper;
import com.luoyang.museum.service.CategoryService;
import com.luoyang.museum.vo.CategoryVO;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.util.StringUtils;

import java.util.List;

@Service
@RequiredArgsConstructor
public class CategoryServiceImpl implements CategoryService {

    private final RelicCategoryMapper categoryMapper;

    @Override
    public List<CategoryVO> list(String type) {
        List<RelicCategory> list = categoryMapper.selectList(Wrappers.<RelicCategory>lambdaQuery()
                .eq(StringUtils.hasText(type), RelicCategory::getType, type)
                .orderByAsc(RelicCategory::getType)
                .orderByAsc(RelicCategory::getSortNo));

        return list.stream().map(item -> {
            CategoryVO vo = new CategoryVO();
            vo.setId(item.getId());
            vo.setType(item.getType());
            vo.setName(item.getName());
            vo.setSortNo(item.getSortNo());
            return vo;
        }).toList();
    }
}
