-- ============================================================
-- 增量脚本 08：补充「汉」「北朝」两个朝代分类
--
-- 背景：部分藏品官网只标注「汉」「北朝」，无法确认是西汉还是东汉、
--       也无法确认属于北朝的哪一个王朝。为避免主观拆分，新增这两个分类项。
-- 排序：「汉」放在秦之后、西汉之前；「北朝」放在西晋之后、北魏之前。
-- 可重复执行。
-- ============================================================

USE `luoyang_museum`;

INSERT INTO `relic_category` (`type`, `name`, `sort_no`)
VALUES ('dynasty', '汉', 65),
       ('dynasty', '北朝', 105)
ON DUPLICATE KEY UPDATE `sort_no` = VALUES(`sort_no`);

SELECT id, name, sort_no FROM `relic_category` WHERE `type` = 'dynasty' ORDER BY sort_no, id;