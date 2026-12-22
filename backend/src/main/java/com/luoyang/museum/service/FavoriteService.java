package com.luoyang.museum.service;

import com.luoyang.museum.common.PageResult;
import com.luoyang.museum.vo.RelicListVO;

public interface FavoriteService {

    void add(Long userId, Long relicId);

    void remove(Long userId, Long relicId);

    boolean exists(Long userId, Long relicId);

    PageResult<RelicListVO> page(Long userId, int page, int size);

    long count(Long userId);
}
