-- 增量脚本 15：令牌版本号（改密后旧令牌立即失效）

USE `luoyang_museum`;

SET @sql = (SELECT IF(
  (SELECT COUNT(*) FROM information_schema.COLUMNS WHERE TABLE_SCHEMA='luoyang_museum' AND TABLE_NAME='sys_user' AND COLUMN_NAME='token_version') = 0,
  'ALTER TABLE `sys_user` ADD COLUMN `token_version` int NOT NULL DEFAULT 0 COMMENT ''令牌版本''',
  'SELECT 1'));
PREPARE stmt FROM @sql; EXECUTE stmt; DEALLOCATE PREPARE stmt;
