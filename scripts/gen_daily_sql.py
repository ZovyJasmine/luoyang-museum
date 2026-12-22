sql = '''-- ============================================================
-- 增量脚本 11：每日一物锁定表
--
-- 背景：原来的「今天第几天 % 上架总数」做法，一旦上下架导致总数变化，
--       当天推荐就会跳变。改为每天首次访问时选定并落库，当天不再变化。
-- 可重复执行。
-- ============================================================

USE `luoyang_museum`;

CREATE TABLE IF NOT EXISTS `daily_relic` (
  `stat_date` date NOT NULL COMMENT '日期',
  `relic_id` bigint NOT NULL COMMENT '当天推荐的文物ID',
  `create_time` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`stat_date`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='每日一物锁定记录';
'''
open(r"D:\毕业设计\backend\src\main\resources\db\migration-11-daily-relic.sql", "w", encoding="utf-8", newline="").write(sql)
print("migration-11 已生成")