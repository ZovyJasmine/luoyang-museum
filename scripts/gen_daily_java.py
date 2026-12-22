import os
B = r"D:\毕业设计\backend\src\main\java\com\luoyang\museum"
def w(rel, s):
    p = os.path.join(B, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w", encoding="utf-8", newline="").write(s)
    print("写入", rel)

w(r"entity\DailyRelic.java", """package com.luoyang.museum.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.time.LocalDate;
import java.time.LocalDateTime;

/** 每日一物锁定记录：一天一条，保证当天推荐不随上下架变化。 */
@Data
@TableName("daily_relic")
public class DailyRelic {

    @TableId(type = IdType.INPUT)
    private LocalDate statDate;

    private Long relicId;

    private LocalDateTime createTime;
}
""")

w(r"mapper\DailyRelicMapper.java", """package com.luoyang.museum.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.luoyang.museum.entity.DailyRelic;

public interface DailyRelicMapper extends BaseMapper<DailyRelic> {
}
""")