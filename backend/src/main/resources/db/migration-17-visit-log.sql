-- 增量脚本 17：文物每日访问统计（后台趋势图用）

USE `luoyang_museum`;

CREATE TABLE IF NOT EXISTS `visit_log` (
  `id` bigint NOT NULL AUTO_INCREMENT COMMENT '主键',
  `stat_date` date NOT NULL COMMENT '日期',
  `relic_id` bigint NOT NULL COMMENT '文物ID',
  `visit_count` int NOT NULL DEFAULT 0 COMMENT '当天访问次数',
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_date_relic` (`stat_date`,`relic_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='文物每日访问量';
