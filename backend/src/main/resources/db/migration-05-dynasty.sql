-- ============================================================
-- 增量脚本 05：年代字段由「大类 + 补充」合并为「具体朝代」
--
-- 背景：原来 dynasty 存"魏晋南北朝""夏商周"这类大类，另用 period_text 存"西晋"，
--       两列容易互相矛盾（如"王作"铜鼎大类写战国、补充写春秋）。
--       现改为：dynasty 直接存具体朝代，period_text 取消。
--
-- 注意执行顺序：必须先删旧的大类，再插入新朝代。
--       因为旧分类里有"战国""宋"，与新分类同名，
--       先插会被 (type,name) 唯一索引挡掉，随后又删掉，导致分类丢失。
-- ============================================================

USE `luoyang_museum`;

-- ---------- 1. 按原 period_text 把文物指向新朝代 ID ----------
UPDATE `relic` SET `dynasty_id` = 101 WHERE `period_text` IN ('夏','夏代');
UPDATE `relic` SET `dynasty_id` = 102 WHERE `period_text` IN ('商','商代');
UPDATE `relic` SET `dynasty_id` = 103 WHERE `period_text` IN ('西周');
UPDATE `relic` SET `dynasty_id` = 104 WHERE `period_text` IN ('春秋');
UPDATE `relic` SET `dynasty_id` = 105 WHERE `period_text` IN ('战国');
UPDATE `relic` SET `dynasty_id` = 106 WHERE `period_text` IN ('秦','秦代');
UPDATE `relic` SET `dynasty_id` = 107 WHERE `period_text` IN ('西汉');
UPDATE `relic` SET `dynasty_id` = 108 WHERE `period_text` IN ('东汉');
UPDATE `relic` SET `dynasty_id` = 109 WHERE `period_text` IN ('曹魏');
UPDATE `relic` SET `dynasty_id` = 110 WHERE `period_text` IN ('西晋');
UPDATE `relic` SET `dynasty_id` = 111 WHERE `period_text` IN ('北魏');
UPDATE `relic` SET `dynasty_id` = 112 WHERE `period_text` IN ('隋','隋代');
UPDATE `relic` SET `dynasty_id` = 113 WHERE `period_text` IN ('唐','唐代');
UPDATE `relic` SET `dynasty_id` = 114 WHERE `period_text` IN ('宋','宋代');
UPDATE `relic` SET `dynasty_id` = 115 WHERE `period_text` IN ('金','金代');
UPDATE `relic` SET `dynasty_id` = 116 WHERE `period_text` IN ('元','元代');
UPDATE `relic` SET `dynasty_id` = 117 WHERE `period_text` IN ('明','明代');
UPDATE `relic` SET `dynasty_id` = 118 WHERE `period_text` IN ('清','清代');

-- ---------- 2. 删除旧的大类年代 ----------
DELETE FROM `relic_category` WHERE `type` = 'dynasty' AND `id` < 100;

-- ---------- 3. 建立新朝代字典 ----------
INSERT IGNORE INTO `relic_category` (`id`, `type`, `name`, `sort_no`) VALUES
  (101, 'dynasty', '夏',   10),
  (102, 'dynasty', '商',   20),
  (103, 'dynasty', '西周', 30),
  (104, 'dynasty', '春秋', 40),
  (105, 'dynasty', '战国', 50),
  (106, 'dynasty', '秦',   60),
  (107, 'dynasty', '西汉', 70),
  (108, 'dynasty', '东汉', 80),
  (109, 'dynasty', '曹魏', 90),
  (110, 'dynasty', '西晋', 100),
  (111, 'dynasty', '北魏', 110),
  (112, 'dynasty', '隋',   120),
  (113, 'dynasty', '唐',   130),
  (114, 'dynasty', '宋',   140),
  (115, 'dynasty', '金',   150),
  (116, 'dynasty', '元',   160),
  (117, 'dynasty', '明',   170),
  (118, 'dynasty', '清',   180);

-- ---------- 4. 去掉冗余的 period_text ----------
ALTER TABLE `relic` DROP COLUMN `period_text`;

-- ---------- 5. 自检 ----------
SELECT c.`name` AS 朝代, COUNT(r.`id`) AS 数量
FROM `relic_category` c
LEFT JOIN `relic` r ON r.`dynasty_id` = c.`id` AND r.`deleted` = 0
WHERE c.`type` = 'dynasty'
GROUP BY c.`id`, c.`name`, c.`sort_no`
ORDER BY c.`sort_no`;
