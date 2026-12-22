package com.luoyang.museum.service;

import com.luoyang.museum.dto.CategorySaveDTO;

public interface AdminCategoryService {

    Long create(CategorySaveDTO dto);

    void update(Long id, CategorySaveDTO dto);

    void delete(Long id);
}
