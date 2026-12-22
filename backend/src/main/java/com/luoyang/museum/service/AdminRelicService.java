package com.luoyang.museum.service;

import com.luoyang.museum.common.PageResult;
import com.luoyang.museum.dto.RelicSaveDTO;
import com.luoyang.museum.vo.AdminRelicVO;
import com.luoyang.museum.vo.RelicDetailVO;

public interface AdminRelicService {

    PageResult<AdminRelicVO> page(String keyword, Integer status, int page, int size);

    RelicDetailVO detail(Long id);

    Long create(RelicSaveDTO dto);

    void update(Long id, RelicSaveDTO dto);

    void delete(Long id);

    void updateStatus(Long id, Integer status);
}
