package com.luoyang.museum.service;

import com.luoyang.museum.vo.CategoryVO;

import java.util.List;

public interface CategoryService {

    /**
     * 查询分类。
     * @param type dynasty（朝代）/ category（文物分类），传空则返回全部
     */
    List<CategoryVO> list(String type);
}

