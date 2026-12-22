-- ============================================================
-- 修复脚本 06：补回 migration-05 丢失的两个朝代分类
-- 原因：旧分类里已有"战国""宋"，新分类用同名插入时被唯一索引挡掉，
--       随后旧分类被删除，导致这两个朝代彻底丢失。
-- 本脚本可重复执行。
-- ============================================================

USE `luoyang_museum`;

INSERT IGNORE INTO `relic_category` (`id`, `type`, `name`, `sort_no`) VALUES
  (105, 'dynasty', '战国', 50),
  (114, 'dynasty', '宋',   140);

-- 检查是否还有文物指向不存在的分类
SELECT r.`id`, r.`name`, r.`dynasty_id`, r.`category_id`
FROM `relic` r
LEFT JOIN `relic_category` d ON d.`id` = r.`dynasty_id`
LEFT JOIN `relic_category` c ON c.`id` = r.`category_id`
WHERE d.`id` IS NULL OR c.`id` IS NULL;

SELECT c.`name` AS 朝代, COUNT(r.`id`) AS 数量
FROM `relic_category` c
LEFT JOIN `relic` r ON r.`dynasty_id` = c.`id` AND r.`deleted` = 0
WHERE c.`type` = 'dynasty'
GROUP BY c.`id`, c.`name`, c.`sort_no`
ORDER BY c.`sort_no`;
