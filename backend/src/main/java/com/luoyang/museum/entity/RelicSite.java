package com.luoyang.museum.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.math.BigDecimal;
import java.time.LocalDateTime;

/**
 * 文物出土地。地图功能按此表聚合文物。
 * precision 取值：exact-遗址/兴趣点，village-村庄街道，approx-大致位置，unknown-出土地不详。
 */
@Data
@TableName("relic_site")
public class RelicSite {

    @TableId(type = IdType.AUTO)
    private Long id;

    /** 地点名称，如「洛阳北窑庞家沟」 */
    private String name;

    /** 经度（高德坐标系 GCJ-02） */
    private BigDecimal lng;

    /** 纬度（高德坐标系 GCJ-02） */
    private BigDecimal lat;

    /** 位置精度（数据库列名用 accuracy，避开 MySQL 保留字 precision） */
    private String accuracy;

    private Integer sortNo;

    private LocalDateTime createTime;
}
