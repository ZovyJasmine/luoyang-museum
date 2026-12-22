package com.luoyang.museum.service;

import com.luoyang.museum.common.PageResult;
import com.luoyang.museum.dto.RelicQueryDTO;
import com.luoyang.museum.vo.RelicDetailVO;
import com.luoyang.museum.vo.RelicListVO;

import java.util.List;

public interface RelicService {

    /** 条件分页查询 */
    PageResult<RelicListVO> page(RelicQueryDTO query);

    /** 详情，同时浏览量 +1 */
    RelicDetailVO detail(Long id);

    /** 相关推荐 */
    List<RelicListVO> related(Long id, int limit);

    /** 每日一物 */
    RelicDetailVO daily();

    /** 首页精选 */
    List<RelicListVO> featured(int limit);
}
