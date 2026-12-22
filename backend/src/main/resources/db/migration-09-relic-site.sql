-- ============================================================
-- 增量脚本 09：出土地表 + 文物关联出土地
--
-- 背景：地图功能需要按「出土地」聚合文物。原来 relic.provenance 是自由文本，
--       63 件文物有 49 种写法（如「洛阳北窑庞家沟」和「洛阳北窑庞家沟西周墓」实为同一地点）。
--       现抽出 relic_site 表统一管理地点与经纬度，relic 通过 site_id 关联。
--
-- 精度说明：exact-遗址/兴趣点 exact；village-村庄街道；approx-大致；unknown-出土地不详
-- 可重复执行。
-- ============================================================

USE `luoyang_museum`;

CREATE TABLE IF NOT EXISTS `relic_site` (
  `id` bigint NOT NULL AUTO_INCREMENT COMMENT '主键',
  `name` varchar(100) NOT NULL COMMENT '地点名称',
  `lng` decimal(10,6) NOT NULL COMMENT '经度',
  `lat` decimal(10,6) NOT NULL COMMENT '纬度',
  `accuracy` varchar(20) NOT NULL DEFAULT 'village' COMMENT '位置精度：exact/village/approx/unknown',
  `sort_no` int NOT NULL DEFAULT 0 COMMENT '排序号',
  `create_time` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_site_name` (`name`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='文物出土地';

-- relic 增加出土地外键（若已存在则跳过）
SET @sql = (SELECT IF(
  (SELECT COUNT(*) FROM information_schema.COLUMNS WHERE TABLE_SCHEMA='luoyang_museum' AND TABLE_NAME='relic' AND COLUMN_NAME='site_id') = 0,
  'ALTER TABLE `relic` ADD COLUMN `site_id` bigint NULL COMMENT ''出土地ID，关联 relic_site'' AFTER `provenance`',
  'SELECT 1'));
PREPARE stmt FROM @sql; EXECUTE stmt; DEALLOCATE PREPARE stmt;

-- 出土地数据
INSERT INTO `relic_site` (`id`,`name`,`lng`,`lat`,`accuracy`,`sort_no`) VALUES
(1, '偃师城关下田寨', 112.783129, 34.728766, 'village', 10),
(2, '洛阳七里河', 112.415793, 34.659625, 'village', 20),
(3, '洛阳中州渠', 112.525000, 34.680000, 'approx', 30),
(4, '洛阳伊川', 112.425751, 34.421741, 'village', 40),
(5, '偃师二里头遗址', 112.694607, 34.681688, 'exact', 50),
(6, '偃师寇店镇西朱村', 112.643420, 34.549516, 'village', 60),
(7, '偃师小湾村', 112.656226, 34.709637, 'approx', 70),
(8, '偃师山化乡王窑村', 112.859581, 34.716654, 'village', 80),
(9, '洛阳关林', 112.474575, 34.610186, 'exact', 90),
(10, '洛阳北窑庞家沟', 112.486965, 34.703473, 'village', 100),
(11, '洛阳岳家村', 112.467072, 34.695321, 'village', 110),
(12, '洛阳五女冢', 112.411289, 34.681815, 'village', 120),
(13, '洛阳唐城花园', 112.486378, 34.695358, 'exact', 130),
(14, '洛阳唐宫路小学', 112.439602, 34.673757, 'exact', 140),
(15, '孟津翟泉村（白马寺北）', 112.605311, 34.721828, 'exact', 150),
(16, '宜阳马窑村', 112.343043, 34.537129, 'village', 160),
(17, '偃师佃庄乡大郊村', 112.613997, 34.675071, 'village', 170),
(18, '孟津南陈村', 112.481579, 34.762281, 'village', 180),
(19, '孟津油坊村', 112.608388, 34.831021, 'village', 190),
(20, '西工小屯村', 112.422355, 34.673474, 'village', 200),
(21, '洛阳供电局加工厂', 112.389432, 34.667843, 'approx', 210),
(22, '洛宁陈吴乡西寨子村', 111.664159, 34.360901, 'village', 220),
(23, '涧西曹魏正始八年墓', 112.395766, 34.658177, 'village', 230),
(24, '洛阳白居易故居', 112.508510, 34.645344, 'exact', 240),
(25, '洛阳第27中学', 112.447725, 34.666425, 'exact', 250),
(26, '洛阳机瓦厂', 112.494825, 34.675081, 'approx', 260),
(27, '汉魏故城永宁寺遗址', 112.624417, 34.718161, 'exact', 270),
(28, '涧西158厂', 112.400925, 34.638325, 'exact', 280),
(29, '洛阳烧沟', 112.454597, 34.695623, 'village', 290),
(30, '洛阳盘龙冢村', 112.494588, 34.726583, 'village', 300),
(31, '洛阳石化总厂', 112.603002, 34.904942, 'approx', 310),
(32, '西工针织厂', 112.428183, 34.659959, 'village', 320),
(33, '洛阳谷水', 112.351739, 34.678791, 'village', 330),
(34, '邙山冢头村（宣武帝景陵）', 112.406046, 34.734625, 'village', 340),
(35, '邙山上寨村', 112.381287, 34.710290, 'village', 350),
(36, '洛阳小李村', 112.500175, 34.709555, 'village', 360),
(37, '洛阳金谷园', 112.428340, 34.675345, 'village', 370),
(38, '洛阳铜加工厂', 112.404146, 34.665502, 'exact', 380),
(39, '洛阳防洪渠二段', 112.425730, 34.648016, 'approx', 390),
(40, '新安小浪底函谷关遗址', 112.169999, 34.719831, 'village', 400),
(41, '龙门安菩夫妇墓', 112.468875, 34.528799, 'approx', 410),
(42, '出土地不详（馆藏）', 112.453895, 34.619702, 'unknown', 420)
ON DUPLICATE KEY UPDATE `lng`=VALUES(`lng`), `lat`=VALUES(`lat`), `accuracy`=VALUES(`accuracy`), `sort_no`=VALUES(`sort_no`);

-- 按原有 provenance 文本回填 site_id
UPDATE `relic` SET `site_id` = 1 WHERE `provenance` IN ('偃师城关下田寨砖厂');
UPDATE `relic` SET `site_id` = 2 WHERE `provenance` IN ('洛阳七里河黄河冶炼厂油库M5');
UPDATE `relic` SET `site_id` = 3 WHERE `provenance` IN ('洛阳中州大渠M45');
UPDATE `relic` SET `site_id` = 4 WHERE `provenance` IN ('洛阳伊川');
UPDATE `relic` SET `site_id` = 5 WHERE `provenance` IN ('洛阳偃师二里头遗址');
UPDATE `relic` SET `site_id` = 6 WHERE `provenance` IN ('洛阳偃师寇店乡西朱村');
UPDATE `relic` SET `site_id` = 7 WHERE `provenance` IN ('洛阳偃师小湾村');
UPDATE `relic` SET `site_id` = 8 WHERE `provenance` IN ('洛阳偃师山化乡王窑村');
UPDATE `relic` SET `site_id` = 9 WHERE `provenance` IN ('洛阳关林地质队','洛阳关林配件厂唐墓');
UPDATE `relic` SET `site_id` = 10 WHERE `provenance` IN ('洛阳北窑庞家沟','洛阳北窑庞家沟西周墓');
UPDATE `relic` SET `site_id` = 11 WHERE `provenance` IN ('洛阳北邙角下岳家村汉墓','洛阳市郊区岳家村M30');
UPDATE `relic` SET `site_id` = 12 WHERE `provenance` IN ('洛阳北郊五女冢西周墓');
UPDATE `relic` SET `site_id` = 13 WHERE `provenance` IN ('洛阳唐城花园');
UPDATE `relic` SET `site_id` = 14 WHERE `provenance` IN ('洛阳唐宫路小学C1M5560');
UPDATE `relic` SET `site_id` = 15 WHERE `provenance` IN ('洛阳孟津翟泉村南白马寺北');
UPDATE `relic` SET `site_id` = 16 WHERE `provenance` IN ('洛阳宜阳县马窑村杨机墓');
UPDATE `relic` SET `site_id` = 17 WHERE `provenance` IN ('洛阳市偃师县佃庄乡大郊村（今太学村）');
UPDATE `relic` SET `site_id` = 18 WHERE `provenance` IN ('洛阳市吉利区南陈村');
UPDATE `relic` SET `site_id` = 19 WHERE `provenance` IN ('洛阳市孟津区油坊村');
UPDATE `relic` SET `site_id` = 20 WHERE `provenance` IN ('洛阳市小屯村地下窖藏');
UPDATE `relic` SET `site_id` = 21 WHERE `provenance` IN ('洛阳市市供电局加工厂战国墓C1M203');
UPDATE `relic` SET `site_id` = 22 WHERE `provenance` IN ('洛阳市洛宁县陈吴乡西寨子村');
UPDATE `relic` SET `site_id` = 23 WHERE `provenance` IN ('洛阳市涧西区曹魏正始八年墓');
UPDATE `relic` SET `site_id` = 24 WHERE `provenance` IN ('洛阳市白居易故居');
UPDATE `relic` SET `site_id` = 25 WHERE `provenance` IN ('洛阳市西工区第27中春秋墓');
UPDATE `relic` SET `site_id` = 26 WHERE `provenance` IN ('洛阳机瓦厂M202','洛阳机瓦厂唐墓','洛阳机瓦厂汉墓');
UPDATE `relic` SET `site_id` = 27 WHERE `provenance` IN ('洛阳永宁寺遗址');
UPDATE `relic` SET `site_id` = 28 WHERE `provenance` IN ('洛阳涧西158厂汉墓');
UPDATE `relic` SET `site_id` = 29 WHERE `provenance` IN ('洛阳烧沟汉墓LSM147');
UPDATE `relic` SET `site_id` = 30 WHERE `provenance` IN ('洛阳盘龙冢村元邵墓');
UPDATE `relic` SET `site_id` = 31 WHERE `provenance` IN ('洛阳石化总厂中空纤维C9M2365');
UPDATE `relic` SET `site_id` = 32 WHERE `provenance` IN ('洛阳西工区针织厂战国墓C1M3943');
UPDATE `relic` SET `site_id` = 33 WHERE `provenance` IN ('洛阳谷水晋墓FM4');
UPDATE `relic` SET `site_id` = 34 WHERE `provenance` IN ('洛阳邙山冢头村宣武帝景陵');
UPDATE `relic` SET `site_id` = 35 WHERE `provenance` IN ('洛阳邙山红山乡上寨村');
UPDATE `relic` SET `site_id` = 36 WHERE `provenance` IN ('洛阳郊区小李村');
UPDATE `relic` SET `site_id` = 37 WHERE `provenance` IN ('洛阳金谷园铁路列车段');
UPDATE `relic` SET `site_id` = 38 WHERE `provenance` IN ('洛阳铜加工厂');
UPDATE `relic` SET `site_id` = 39 WHERE `provenance` IN ('洛阳防洪渠二段M72');
UPDATE `relic` SET `site_id` = 40 WHERE `provenance` IN ('洛阳黄河小浪底函谷关建筑遗址');
UPDATE `relic` SET `site_id` = 41 WHERE `provenance` IN ('洛阳龙门唐定远将军安菩夫妇墓');
UPDATE `relic` SET `site_id` = 42 WHERE `provenance` IN ('机关南墙外采集','洛阳公安局九科拨交','洛阳');

SELECT s.id, s.name, s.lng, s.lat, s.precision, COUNT(r.id) AS relic_cnt
FROM relic_site s LEFT JOIN relic r ON r.site_id = s.id AND r.deleted = 0
GROUP BY s.id ORDER BY s.sort_no;