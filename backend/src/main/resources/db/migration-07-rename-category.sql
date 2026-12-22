-- ============================================================
-- 增量脚本 07：「材质」更名为「文物分类」
--
-- 原因：青铜器、陶器、唐三彩、玉器、佛教造像、石刻 是博物馆的藏品分类，
--       不是器物材质（唐三彩既不是单纯的陶也不是瓷）。
--       统一改称「文物分类」，内部 type 值由 material 改为 category。
-- 可重复执行。
-- ============================================================

USE `luoyang_museum`;

UPDATE `relic_category` SET `type` = 'category' WHERE `type` = 'material';

SELECT `type`, COUNT(*) AS 数量 FROM `relic_category` GROUP BY `type`;
SELECT c.`name` AS 文物分类, COUNT(r.`id`) AS 文物数
FROM `relic_category` c
LEFT JOIN `relic` r ON r.`category_id` = c.`id` AND r.`deleted` = 0
WHERE c.`type` = 'category'
GROUP BY c.`id`, c.`name`, c.`sort_no`
ORDER BY c.`sort_no`;

