-- 增量脚本 14：邮箱与密码重置验证码

USE `luoyang_museum`;

SET @sql = (SELECT IF(
  (SELECT COUNT(*) FROM information_schema.COLUMNS WHERE TABLE_SCHEMA='luoyang_museum' AND TABLE_NAME='sys_user' AND COLUMN_NAME='email') = 0,
  'ALTER TABLE `sys_user` ADD COLUMN `email` varchar(100) NULL COMMENT ''邮箱'' AFTER `nickname`',
  'SELECT 1'));
PREPARE stmt FROM @sql; EXECUTE stmt; DEALLOCATE PREPARE stmt;

CREATE TABLE IF NOT EXISTS `email_code` (
  `id` bigint NOT NULL AUTO_INCREMENT COMMENT '主键',
  `username` varchar(50) NOT NULL COMMENT '用户名',
  `email` varchar(100) NOT NULL COMMENT '接收邮箱',
  `code` varchar(10) NOT NULL COMMENT '验证码',
  `scene` varchar(20) NOT NULL DEFAULT 'reset' COMMENT '场景',
  `expire_time` datetime NOT NULL COMMENT '过期时间',
  `used` tinyint NOT NULL DEFAULT 0 COMMENT '0-未使用 1-已使用',
  `create_time` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `idx_code_user` (`username`,`scene`,`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='邮箱验证码';
