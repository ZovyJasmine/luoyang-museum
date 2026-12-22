-- ============================================================
-- 增量脚本 03：文物分类对齐洛阳博物馆官网 + 编号改为平台编号
--
-- 【执行前请先备份】可以把 luoyang_museum 库导出一次再执行。
-- 执行方式：IDEA 数据库控制台（连接 luoyang_museum）整体执行。
-- 本脚本可重复执行，不会产生重复数据。
-- ============================================================

USE `luoyang_museum`;

-- ---------- 1. 文物分类对齐官网 ----------
-- 官网分类：青铜器 / 陶器 / 瓷器 / 玉器 / 佛教造像 / 石刻
-- 另加：唐三彩（洛阳地域特色）、木雕（金丝楠木塔需要）
UPDATE `relic_category` SET `name` = '陶器' WHERE `id` = 12 AND `type` = 'category';
UPDATE `relic_category` SET `name` = '玉器' WHERE `id` = 14 AND `type` = 'category';

INSERT IGNORE INTO `relic_category` (`id`, `type`, `name`, `sort_no`) VALUES
  (20, 'category', '瓷器',     30),
  (21, 'category', '佛教造像', 60);

UPDATE `relic_category` SET `sort_no` = 10 WHERE `id` = 11; -- 青铜器
UPDATE `relic_category` SET `sort_no` = 20 WHERE `id` = 12; -- 陶器
UPDATE `relic_category` SET `sort_no` = 30 WHERE `id` = 20; -- 瓷器
UPDATE `relic_category` SET `sort_no` = 40 WHERE `id` = 13; -- 唐三彩
UPDATE `relic_category` SET `sort_no` = 50 WHERE `id` = 14; -- 玉器
UPDATE `relic_category` SET `sort_no` = 60 WHERE `id` = 21; -- 佛教造像
UPDATE `relic_category` SET `sort_no` = 70 WHERE `id` = 15; -- 石刻
UPDATE `relic_category` SET `sort_no` = 80 WHERE `id` = 19; -- 木雕

-- ---------- 2. 迁移已有 15 条文物的文物分类 ----------
-- 白瓷属于瓷器，从"陶器"（原陶瓷 12）移到"瓷器"（20）
UPDATE `relic` SET `category_id` = 20 WHERE `id` = 11 AND `category_id` = 12;
-- 北魏泥塑佛面像属于佛教造像，从"石刻"（15）移到"佛教造像"（21）
UPDATE `relic` SET `category_id` = 21 WHERE `id` = 4 AND `category_id` = 15;

-- ---------- 3. 编号改为平台编号 LYB-0001 形式 ----------
-- 馆藏编号官方未公开，统一使用平台内部编号，仅用于系统标识
UPDATE `relic` SET `relic_no` = CONCAT('LYB-', LPAD(`id`, 4)) WHERE `id` BETWEEN 1 AND 15;

-- ---------- 4. 删除没有被引用的多余分类 ----------
-- 金银器 / 书画 / 织绣 官网没有，且当前没有文物使用
DELETE FROM `relic_category`
WHERE `id` IN (16, 17, 18)
  AND `id` NOT IN (SELECT `category_id` FROM `relic`);

-- ---------- 5. 执行结果自检 ----------
SELECT c.`type`, c.`name`, COUNT(r.`id`) AS relic_count
FROM `relic_category` c
LEFT JOIN `relic` r ON r.`category_id` = c.`id` AND r.`deleted` = 0
GROUP BY c.`id`, c.`type`, c.`name`, c.`sort_no`
ORDER BY c.`type` DESC, c.`sort_no` ASC;



