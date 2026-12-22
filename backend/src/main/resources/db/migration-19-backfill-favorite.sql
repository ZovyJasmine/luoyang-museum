-- 增量脚本 19：把已有收藏补齐为行为记录（权重 ×3 依赖它）

USE `luoyang_museum`;

INSERT INTO `user_behavior` (`user_id`,`behavior_type`,`relic_id`,`dynasty_id`,`category_id`,`create_time`)
SELECT f.user_id, 'favorite', f.relic_id, r.dynasty_id, r.category_id, f.create_time
FROM `user_favorite` f JOIN `relic` r ON r.id = f.relic_id
WHERE NOT EXISTS (
  SELECT 1 FROM `user_behavior` b
  WHERE b.user_id = f.user_id AND b.behavior_type = 'favorite' AND b.relic_id = f.relic_id
);
