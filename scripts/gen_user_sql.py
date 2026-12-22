sql = '''-- ============================================================
-- 增量脚本 12：前台用户与收藏
--
-- 说明：原来只有 sys_admin（后台管理员），现在增加普通用户体系。
--       user_favorite 用 (user_id, relic_id) 唯一索引，天然防止重复收藏。
-- 可重复执行。
-- ============================================================

USE `luoyang_museum`;

CREATE TABLE IF NOT EXISTS `sys_user` (
  `id` bigint NOT NULL AUTO_INCREMENT COMMENT '主键',
  `username` varchar(50) NOT NULL COMMENT '用户名',
  `password` varchar(100) NOT NULL COMMENT '密码（BCrypt）',
  `nickname` varchar(50) DEFAULT NULL COMMENT '昵称',
  `avatar` varchar(255) DEFAULT NULL COMMENT '头像地址',
  `status` tinyint NOT NULL DEFAULT 1 COMMENT '1-正常 0-禁用',
  `create_time` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `update_time` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_user_username` (`username`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='前台用户';

CREATE TABLE IF NOT EXISTS `user_favorite` (
  `id` bigint NOT NULL AUTO_INCREMENT COMMENT '主键',
  `user_id` bigint NOT NULL COMMENT '用户ID',
  `relic_id` bigint NOT NULL COMMENT '文物ID',
  `create_time` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_user_relic` (`user_id`,`relic_id`),
  KEY `idx_fav_user` (`user_id`),
  KEY `idx_fav_relic` (`relic_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='用户收藏';
'''
open(r"D:\毕业设计\backend\src\main\resources\db\migration-12-user.sql", "w", encoding="utf-8", newline="").write(sql)
print("migration-12 已生成")