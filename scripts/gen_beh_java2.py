p = r"D:\毕业设计\backend\src\main\java\com\luoyang\museum\service\RecommendService.java"
open(p, "w", encoding="utf-8", newline="").write("""package com.luoyang.museum.service;

import com.luoyang.museum.dto.BehaviorDTO;
import com.luoyang.museum.vo.RelicListVO;

import java.util.List;

public interface RecommendService {

    /** 记录一条行为（浏览/搜索） */
    void record(Long userId, BehaviorDTO dto);

    /** 根据行为偏好推荐文物 */
    List<RelicListVO> recommend(Long userId, int limit);
}
""")
print("RecommendService 已生成")