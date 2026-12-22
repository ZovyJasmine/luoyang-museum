package com.luoyang.museum.entity;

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
