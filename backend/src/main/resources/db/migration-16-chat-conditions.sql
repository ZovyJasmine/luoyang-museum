-- 增量脚本 16：记录每轮检索条件，供多轮指代复用

USE `luoyang_museum`;

SET @sql = (SELECT IF(
  (SELECT COUNT(*) FROM information_schema.COLUMNS WHERE TABLE_SCHEMA='luoyang_museum' AND TABLE_NAME='chat_message' AND COLUMN_NAME='conditions') = 0,
  'ALTER TABLE `chat_message` ADD COLUMN `conditions` varchar(500) NULL COMMENT ''本轮检索条件JSON''',
  'SELECT 1'));
PREPARE stmt FROM @sql; EXECUTE stmt; DEALLOCATE PREPARE stmt;
