package com.luoyang.museum.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.luoyang.museum.entity.UserBehavior;
import org.apache.ibatis.annotations.Param;
import org.apache.ibatis.annotations.Select;

import java.util.List;
import java.util.Map;

public interface UserBehaviorMapper extends BaseMapper<UserBehavior> {

    /** 用户偏好分类 Top N（按行为次数） */
    @Select("SELECT category_id AS categoryId, "
            + "SUM(CASE WHEN behavior_type = 'favorite' THEN 3 ELSE 1 END) AS score "
            + "FROM user_behavior WHERE user_id = #{userId} AND category_id IS NOT NULL "
            + "GROUP BY category_id ORDER BY score DESC LIMIT #{limit}")
    List<Map<String, Object>> selectTopCategories(@Param("userId") Long userId, @Param("limit") int limit);

    /** 用户浏览过的文物ID */
    @Select("SELECT DISTINCT relic_id FROM user_behavior WHERE user_id = #{userId} AND relic_id IS NOT NULL")
    List<Long> selectViewedRelicIds(@Param("userId") Long userId);
}
