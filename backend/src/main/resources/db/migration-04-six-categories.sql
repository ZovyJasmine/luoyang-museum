-- ============================================================
-- 增量脚本 04：文物分类最终收敛为洛阳博物馆官网的 6 类
--
-- 官网分类：青铜器、陶器、瓷器、玉器、佛教造像、石刻
-- 本脚本在 03 的基础上继续调整，可重复执行。
-- 执行顺序：先 migration-02（加 level/hall）、migration-03，再执行本脚本。
-- ============================================================

USE `luoyang_museum`;

-- ---------- 1. 确保 6 类都存在且名称正确 ----------
INSERT IGNORE INTO `relic_category` (`id`, `type`, `name`, `sort_no`) VALUES
  (11, 'category', '青铜器',    10),
  (12, 'category', '陶器',      20),
  (20, 'category', '瓷器',      30),
  (14, 'category', '玉器',      40),
  (21, 'category', '佛教造像',  50),
  (15, 'category', '石刻',      60);

UPDATE `relic_category` SET `name` = '陶器' WHERE `id` = 12 AND `type` = 'category';
UPDATE `relic_category` SET `name` = '玉器' WHERE `id` = 14 AND `type` = 'category';
UPDATE `relic_category` SET `sort_no` = 10 WHERE `id` = 11;
UPDATE `relic_category` SET `sort_no` = 20 WHERE `id` = 12;
UPDATE `relic_category` SET `sort_no` = 30 WHERE `id` = 20;
UPDATE `relic_category` SET `sort_no` = 40 WHERE `id` = 14;
UPDATE `relic_category` SET `sort_no` = 50 WHERE `id` = 21;
UPDATE `relic_category` SET `sort_no` = 60 WHERE `id` = 15;

-- ---------- 2. 唐三彩归入陶器 ----------
-- 唐三彩本质是低温铅釉陶器，官网未单列，统一归到「陶器」
UPDATE `relic` SET `category_id` = 12 WHERE `category_id` = 13;

-- ---------- 3. 金丝楠木塔没有对应的官网分类，删除该示例数据 ----------
-- 这是系统初始化时插入的示例数据，非真实采集数据，可安全删除。
-- 如果以后要展示它，需要单独增设分类。
DELETE FROM `relic_color` WHERE `relic_id` = 12;
DELETE FROM `relic_image` WHERE `relic_id` = 12;
DELETE FROM `relic` WHERE `id` = 12 AND `name` = '清代金丝楠木塔';

-- ---------- 4. 删除不再使用的分类 ----------
DELETE FROM `relic_category`
WHERE `id` IN (13, 16, 17, 18, 19)
  AND `id` NOT IN (SELECT `category_id` FROM `relic`);

-- ---------- 5. 结果自检 ----------
SELECT c.`name` AS 文物分类, COUNT(r.`id`) AS 文物数量
FROM `relic_category` c
LEFT JOIN `relic` r ON r.`category_id` = c.`id` AND r.`deleted` = 0
WHERE c.`type` = 'category'
GROUP BY c.`id`, c.`name`, c.`sort_no`
ORDER BY c.`sort_no`;



