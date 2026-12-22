package com.luoyang.museum.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.luoyang.museum.entity.RelicCategory;

/**
 * BaseMapper 已提供 insert / selectById / updateById / deleteById 等常用方法，
 * 只有多表关联查询才需要自己写 SQL（见 resources/mapper 下的 XML）。
 */
public interface RelicCategoryMapper extends BaseMapper<RelicCategory> {
}
