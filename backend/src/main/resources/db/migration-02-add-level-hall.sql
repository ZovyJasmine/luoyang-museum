-- ============================================================
-- 增量脚本 02：为 relic 表增加「文物级别」和「现展展厅」
-- 执行方式：在 IDEA 数据库控制台（连接 luoyang_museum）中整体执行
-- 说明：MySQL 8 不支持 ADD COLUMN IF NOT EXISTS，
--       若提示 Duplicate column name，说明已经加过了，忽略即可。
-- ============================================================

USE `luoyang_museum`;

ALTER TABLE `relic`
    ADD COLUMN `level` tinyint      NULL COMMENT '文物级别：1-一级 2-二级 3-三级，空为未定级' AFTER `unearthed_year`,
    ADD COLUMN `hall`  varchar(100) NULL COMMENT '现展展厅' AFTER `level`;

-- 可选：先给代表性文物填上示例值，方便界面看到效果（可自行修改或删除）
-- UPDATE `relic` SET `level` = 1 WHERE `id` IN (1, 2, 3, 4, 5, 12);
-- UPDATE `relic` SET `hall` = '一层石刻厅' WHERE `id` IN (2, 4);
