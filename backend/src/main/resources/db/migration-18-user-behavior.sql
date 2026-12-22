-- 增量脚本 18：会话绑定账号 + 用户行为采集

USE `luoyang_museum`;

SET @sql = (SELECT IF(
  (SELECT COUNT(*) FROM information_schema.COLUMNS WHERE TABLE_SCHEMA='luoyang_museum' AND TABLE_NAME='chat_session' AND COLUMN_NAME='user_id') = 0,
  'ALTER TABLE `chat_session` ADD COLUMN `user_id` bigint NULL COMMENT ''关联的前台用户，NULL 表示匿名'' AFTER `session_key`',
  'SELECT 1'));
PREPARE stmt FROM @sql; EXECUTE stmt; DEALLOCATE PREPARE stmt;

CREATE TABLE IF NOT EXISTS `user_behavior` (
  `id` bigint NOT NULL AUTO_INCREMENT COMMENT '主键',
  `user_id` bigint NOT NULL COMMENT '用户ID',
  `behavior_type` varchar(20) NOT NULL COMMENT 'view-浏览 search-搜索提问',
  `relic_id` bigint DEFAULT NULL COMMENT '浏览的文物ID',
  `keyword` varchar(100) DEFAULT NULL COMMENT '搜索/提问关键词',
  `dynasty_id` bigint DEFAULT NULL COMMENT '涉及的朝代',
  `category_id` bigint DEFAULT NULL COMMENT '涉及的分类',
  `create_time` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `idx_beh_user` (`user_id`,`create_time`),
  KEY `idx_beh_cat` (`user_id`,`category_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='用户行为记录';
