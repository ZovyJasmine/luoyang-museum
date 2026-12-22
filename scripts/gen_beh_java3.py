p = r"D:\毕业设计\backend\src\main\java\com\luoyang\museum\service\impl\RecommendServiceImpl.java"
code = """package com.luoyang.museum.service.impl;

import com.luoyang.museum.dto.BehaviorDTO;
import com.luoyang.museum.entity.Relic;
import com.luoyang.museum.entity.UserBehavior;
import com.luoyang.museum.mapper.RelicMapper;
import com.luoyang.museum.mapper.UserBehaviorMapper;
import com.luoyang.museum.service.RecommendService;
import com.luoyang.museum.vo.RelicListVO;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;

@Service
@RequiredArgsConstructor
public class RecommendServiceImpl implements RecommendService {

    private final UserBehaviorMapper behaviorMapper;
    private final RelicMapper relicMapper;

    @Override
    public void record(Long userId, BehaviorDTO dto) {
        UserBehavior b = new UserBehavior();
        b.setUserId(userId);
        b.setBehaviorType(dto.getType());
        b.setKeyword(dto.getKeyword());
        b.setDynastyId(dto.getDynastyId());
        b.setCategoryId(dto.getCategoryId());

        // 浏览行为只带 relicId，这里补全它所属的朝代与分类，偏好统计才用得上
        if ("view".equals(dto.getType()) && dto.getRelicId() != null) {
            b.setRelicId(dto.getRelicId());
            Relic relic = relicMapper.selectById(dto.getRelicId());
            if (relic != null) {
                b.setDynastyId(relic.getDynastyId());
                b.setCategoryId(relic.getCategoryId());
            }
        }
        behaviorMapper.insert(b);
    }

    @Override
    public List<RelicListVO> recommend(Long userId, int limit) {
        int n = Math.min(12, Math.max(1, limit));
        List<RelicListVO> all = relicMapper.selectMapItems();
        if (all.isEmpty()) {
            return List.of();
        }

        // 1) 偏好分类：出现次数越多权重越高
        Map<Long, Integer> preference = new java.util.HashMap<>();
        for (Map<String, Object> row : behaviorMapper.selectTopCategories(userId, 3)) {
            Object cid = row.get("categoryId");
            Object score = row.get("score");
            if (cid instanceof Number && score instanceof Number) {
                preference.put(((Number) cid).longValue(), ((Number) score).intValue());
            }
        }

        // 2) 排除已经看过的，避免推荐重复内容
        Set<Long> viewed = new HashSet<>(behaviorMapper.selectViewedRelicIds(userId));

        List<RelicListVO> pool = new ArrayList<>();
        for (RelicListVO vo : all) {
            if (!viewed.contains(vo.getId())) {
                pool.add(vo);
            }
        }

        // 3) 排序：偏好分类优先，同类里按浏览量；没有偏好的新用户退化为热门推荐
        pool.sort(Comparator
                .comparingInt((RelicListVO vo) -> -preference.getOrDefault(vo.getCategoryId(), 0))
                .thenComparingInt(vo -> -(vo.getViewCount() == null ? 0 : vo.getViewCount())));

        return pool.size() > n ? pool.subList(0, n) : pool;
    }
}
"""
open(p, "w", encoding="utf-8", newline="").write(code)
print("RecommendServiceImpl 已生成")