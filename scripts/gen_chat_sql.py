# -*- coding: utf-8 -*-
sql = '''-- ============================================================
-- 增量脚本 10：智能体对话记录
--
-- 说明：智能体每次对话保存一问一答，便于后台查看用户关心什么。
--       会话由前端生成 session_key（浏览器 localStorage 里的 UUID）。
-- 可重复执行。
-- ============================================================

USE `luoyang_museum`;

CREATE TABLE IF NOT EXISTS `chat_session` (
  `id` bigint NOT NULL AUTO_INCREMENT COMMENT '主键',
  `session_key` varchar(64) NOT NULL COMMENT '前端生成的会话标识',
  `create_time` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `update_time` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_session_key` (`session_key`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='智能体会话';

CREATE TABLE IF NOT EXISTS `chat_message` (
  `id` bigint NOT NULL AUTO_INCREMENT COMMENT '主键',
  `session_id` bigint NOT NULL COMMENT '会话ID',
  `role` varchar(16) NOT NULL COMMENT 'user / assistant',
  `content` text NOT NULL COMMENT '消息内容',
  `intent` varchar(32) DEFAULT NULL COMMENT '识别出的意图',
  `create_time` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `idx_session` (`session_id`,`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='智能体消息';
'''
open(r'D:\毕业设计\backend\src\main\resources\db\migration-10-chat.sql','w',encoding='utf-8',newline='').write(sql)
print('migration-10-chat.sql 已生成')