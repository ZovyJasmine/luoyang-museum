package com.luoyang.museum.service;

import com.luoyang.museum.vo.SiteVO;

import java.util.List;

/**
 * 出土地服务：给地图页提供「地点 + 该地文物」的聚合数据。
 */
public interface SiteService {

    /** 全部出土地，已按展示顺序排好，并带上各自出土的文物 */
    List<SiteVO> listAll();

    /** 单个出土地 */
    SiteVO detail(Long id);
}
