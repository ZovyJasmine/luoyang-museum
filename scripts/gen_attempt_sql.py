sql = '''-- ============================================================
-- 增量脚本 13：登录失败计数与锁定
--
-- 规则：同一用户名连续输错 5 次，锁定 60 秒。
--       登录成功后清零；锁定到期后计数自动重置。
-- 可重复执行。
-- ============================================================

USE `luoyang_museum`;

CREATE TABLE IF NOT EXISTS `login_attempt` (
  `id` bigint NOT NULL AUTO_INCREMENT COMMENT '主键',
  `identifier` varchar(100) NOT NULL COMMENT '用户名（或IP）',
  `attempt_type` varchar(20) NOT NULL DEFAULT 'username' COMMENT 'username / ip',
  `fail_count` int NOT NULL DEFAULT 0 COMMENT '连续失败次数',
  `lock_until` datetime DEFAULT NULL COMMENT '锁定截止时间',
  `update_time` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_type_identifier` (`attempt_type`,`identifier`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='登录失败记录';
'''
open(r"D:\毕业设计\backend\src\main\resources\db\migration-13-login-attempt.sql", "w", encoding="utf-8", newline="").write(sql)
print("migration-13 已生成")