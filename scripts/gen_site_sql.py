# -*- coding: utf-8 -*-
"""生成出土地建表 + 迁移 SQL。"""
import json

d = json.load(open(r'D:\毕业设计\build\site_map.json', encoding='utf-8'))
SITE, MAP = d['site'], d['map']

# 保持固定顺序，id 从 1 开始
order = ['下田寨','七里河','中州渠','伊川','二里头','西朱村','小湾村','王窑村','关林','庞家沟',
         '岳家村','五女冢','唐城花园','唐宫路','翟泉村','马窑村','大郊村','南陈村','油坊村','小屯村',
         '供电局加工厂','西寨子村','正始八年墓','白居易故居','第27中学','机瓦厂','永宁寺','158厂',
         '烧沟','盘龙冢','石化总厂','针织厂','谷水','冢头村','上寨村','小李村','金谷园','铜加工厂',
         '防洪渠','函谷关','安菩墓','不详']
assert set(order) == set(SITE), set(SITE) - set(order)

def q(s):
    return "NULL" if not s else "'" + str(s).replace("\\", "\\\\").replace("'", "\\'") + "'"

L = []
L.append('-- ============================================================')
L.append('-- 增量脚本 09：出土地表 + 文物关联出土地')
L.append('--')
L.append('-- 背景：地图功能需要按「出土地」聚合文物。原来 relic.provenance 是自由文本，')
L.append('--       63 件文物有 49 种写法（如「洛阳北窑庞家沟」和「洛阳北窑庞家沟西周墓」实为同一地点）。')
L.append('--       现抽出 relic_site 表统一管理地点与经纬度，relic 通过 site_id 关联。')
L.append('--')
L.append('-- 精度说明：exact-遗址/兴趣点 exact；village-村庄街道；approx-大致；unknown-出土地不详')
L.append('-- 可重复执行。')
L.append('-- ============================================================')
L.append('')
L.append('USE `luoyang_museum`;')
L.append('')
L.append('CREATE TABLE IF NOT EXISTS `relic_site` (')
L.append('  `id` bigint NOT NULL AUTO_INCREMENT COMMENT \'主键\',')
L.append('  `name` varchar(100) NOT NULL COMMENT \'地点名称\',')
L.append('  `lng` decimal(10,6) NOT NULL COMMENT \'经度\',')
L.append('  `lat` decimal(10,6) NOT NULL COMMENT \'纬度\',')
L.append('  `precision` varchar(20) NOT NULL DEFAULT \'village\' COMMENT \'位置精度：exact/village/approx/unknown\',')
L.append('  `sort_no` int NOT NULL DEFAULT 0 COMMENT \'排序号\',')
L.append('  `create_time` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT \'创建时间\',')
L.append('  PRIMARY KEY (`id`),')
L.append('  UNIQUE KEY `uk_site_name` (`name`)')
L.append(') ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT=\'文物出土地\';')
L.append('')
L.append('-- relic 增加出土地外键（若已存在则跳过）')
L.append("SET @sql = (SELECT IF(")
L.append("  (SELECT COUNT(*) FROM information_schema.COLUMNS WHERE TABLE_SCHEMA='luoyang_museum' AND TABLE_NAME='relic' AND COLUMN_NAME='site_id') = 0,")
L.append("  'ALTER TABLE `relic` ADD COLUMN `site_id` bigint NULL COMMENT ''出土地ID，关联 relic_site'' AFTER `provenance`',")
L.append("  'SELECT 1'));")
L.append('PREPARE stmt FROM @sql; EXECUTE stmt; DEALLOCATE PREPARE stmt;')
L.append('')
L.append('-- 出土地数据')
L.append('INSERT INTO `relic_site` (`id`,`name`,`lng`,`lat`,`precision`,`sort_no`) VALUES')
vals = []
PMAP = {'精确':'exact','遗址':'exact','兴趣点':'exact','村庄':'village','乡镇':'village',
        '街道':'village','区县':'village','厂区':'approx','大致':'approx','不详':'unknown'}
for i, key in enumerate(order, 1):
    name, lng, lat, prec = SITE[key]
    vals.append('(%d, %s, %.6f, %.6f, %s, %d)' % (i, q(name), lng, lat, q(PMAP.get(prec,'village')), i*10))
L.append(',\n'.join(vals))
L.append('ON DUPLICATE KEY UPDATE `lng`=VALUES(`lng`), `lat`=VALUES(`lat`), `precision`=VALUES(`precision`), `sort_no`=VALUES(`sort_no`);')
L.append('')

# 写法 -> site id
L.append('-- 按原有 provenance 文本回填 site_id')
for i, key in enumerate(order, 1):
    provs = [p for p, k in MAP.items() if k == key]
    if not provs: continue
    inlist = ','.join(q(p) for p in provs)
    L.append('UPDATE `relic` SET `site_id` = %d WHERE `provenance` IN (%s);' % (i, inlist))
L.append('')
L.append('SELECT s.id, s.name, s.lng, s.lat, s.precision, COUNT(r.id) AS relic_cnt')
L.append('FROM relic_site s LEFT JOIN relic r ON r.site_id = s.id AND r.deleted = 0')
L.append('GROUP BY s.id ORDER BY s.sort_no;')

sql = '\n'.join(L)
open(r'D:\毕业设计\backend\src\main\resources\db\migration-09-relic-site.sql','w',encoding='utf-8').write(sql)
print('SQL 已生成，地点', len(order), '个，语句', len(L), '行')