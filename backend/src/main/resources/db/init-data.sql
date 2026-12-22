-- ============================================================
-- 初始化数据：朝代 + 文物分类
-- 朝代直接使用具体朝代，不再区分「大类 + 补充」
-- 文物分类与洛阳博物馆官网一致
-- ============================================================

USE `luoyang_museum`;

-- 朝代（type = dynasty）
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

-- 文物分类（type = category）：与洛阳博物馆官网一致
INSERT IGNORE INTO `relic_category` (`id`, `type`, `name`, `sort_no`) VALUES
  (11, 'category', '青铜器',    10),
  (12, 'category', '陶器',      20),
  (20, 'category', '瓷器',      30),
  (14, 'category', '玉器',      40),
  (21, 'category', '佛教造像',  50),
  (15, 'category', '石刻',      60);


