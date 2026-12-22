import os
B = r"D:\毕业设计\backend\src\main\java\com\luoyang\museum"
def w(rel, s):
    p = os.path.join(B, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w", encoding="utf-8", newline="").write(s)
    print("写入", rel)

w(r"entity\UserBehavior.java", """package com.luoyang.museum.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.time.LocalDateTime;

/** 用户行为：浏览文物、搜索筛选、提问。 */
@Data
@TableName("user_behavior")
public class UserBehavior {

    @TableId(type = IdType.AUTO)
    private Long id;

    private Long userId;

    /** view-浏览 search-搜索/提问 */
    private String behaviorType;

    private Long relicId;

    private String keyword;

    private Long dynastyId;

    private Long categoryId;

    private LocalDateTime createTime;
}
""")

w(r"mapper\UserBehaviorMapper.java", """package com.luoyang.museum.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.luoyang.museum.entity.UserBehavior;
import org.apache.ibatis.annotations.Param;
import org.apache.ibatis.annotations.Select;

import java.util.List;
import java.util.Map;

public interface UserBehaviorMapper extends BaseMapper<UserBehavior> {

    /** 用户偏好分类 Top N（按行为次数） */
    @Select("SELECT category_id AS categoryId, COUNT(*) AS score FROM user_behavior "
            + "WHERE user_id = #{userId} AND category_id IS NOT NULL "
            + "GROUP BY category_id ORDER BY score DESC LIMIT #{limit}")
    List<Map<String, Object>> selectTopCategories(@Param("userId") Long userId, @Param("limit") int limit);

    /** 用户浏览过的文物ID */
    @Select("SELECT DISTINCT relic_id FROM user_behavior WHERE user_id = #{userId} AND relic_id IS NOT NULL")
    List<Long> selectViewedRelicIds(@Param("userId") Long userId);
}
""")

w(r"dto\BehaviorDTO.java", """package com.luoyang.museum.dto;

import io.swagger.v3.oas.annotations.media.Schema;
import jakarta.validation.constraints.NotBlank;
import lombok.Data;

@Data
@Schema(description = "用户行为埋点参数")
public class BehaviorDTO {

    @NotBlank(message = "行为类型不能为空")
    @Schema(description = "view-浏览 search-搜索/提问")
    private String type;

    private Long relicId;

    private String keyword;

    private Long dynastyId;

    private Long categoryId;
}
""")