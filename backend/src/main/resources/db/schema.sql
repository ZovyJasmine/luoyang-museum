-- ============================================================
-- 洛阳博物馆文物展示平台 · 数据库建表脚本
-- 执行方式：用 SQLyog / MySQL Workbench 以 root 登录后，整体执行本文件
-- 说明：全部使用 IF NOT EXISTS，重复执行不会删除已有数据
-- ============================================================

CREATE DATABASE IF NOT EXISTS `luoyang_museum`
    DEFAULT CHARACTER SET utf8mb4
    COLLATE utf8mb4_general_ci;

USE `luoyang_museum`;

-- ------------------------------------------------------------
-- 1. 分类字典表
-- 设计说明：朝代和文物分类放在同一张表，用 type 区分。
-- 好处是以后要加"展厅""工艺"等维度时不用新建表。
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS `relic_category` (
  `id`          bigint       NOT NULL AUTO_INCREMENT COMMENT '主键',
  `type`        varchar(20)  NOT NULL                COMMENT '维度：dynasty-朝代 / category-文物分类',
  `name`        varchar(50)  NOT NULL                COMMENT '分类名称',
  `sort_no`     int          NOT NULL DEFAULT 0      COMMENT '排序号，越小越靠前',
  `create_time` datetime     NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_type_name` (`type`, `name`)
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COMMENT = '文物分类字典';

-- ------------------------------------------------------------
-- 2. 文物主表
-- 注意：relic_no 是唯一索引。逻辑删除后编号仍被占用，
--       这是有意的：馆藏编号本身就不应重复使用。
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS `relic` (
  `id`             bigint       NOT NULL AUTO_INCREMENT COMMENT '主键',
  `name`           varchar(100) NOT NULL                COMMENT '文物名称',
  `relic_no`       varchar(50)  NOT NULL                COMMENT '文物编号（馆藏号或平台编号）',
  `dynasty_id`     bigint       NOT NULL                COMMENT '朝代，关联 relic_category.id（type=dynasty）',
  `category_id`    bigint       NOT NULL                COMMENT '文物分类，关联 relic_category.id',
  `size_text`      varchar(200) NULL                    COMMENT '尺寸，如 高50.3厘米、口径16.3厘米、直径19.5厘米',
  `weight_text`    varchar(50)  NULL                    COMMENT '重量',
  `provenance`     varchar(200) NULL                    COMMENT '出土地 / 来源',
  `unearthed_year` varchar(20)  NULL                    COMMENT '出土年份',
  `level`          tinyint      NULL                    COMMENT '文物级别：1-一级 2-二级 3-三级，空为未定级',
  `hall`           varchar(100) NULL                    COMMENT '现展展厅',
  `summary`        varchar(500) NULL                    COMMENT '一句话简介（列表卡片用）',
  `description`    text         NULL                    COMMENT '详细介绍',
  `cover_url`      varchar(255) NULL                    COMMENT '封面图相对路径',
  `status`         tinyint      NOT NULL DEFAULT 1      COMMENT '0-草稿 1-上架',
  `is_featured`    tinyint      NOT NULL DEFAULT 0      COMMENT '0-普通 1-首页精选',
  `view_count`     int          NOT NULL DEFAULT 0      COMMENT '浏览量',
  `sort_no`        int          NOT NULL DEFAULT 0      COMMENT '排序号',
  `create_time`    datetime     NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `update_time`    datetime     NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  `deleted`        tinyint      NOT NULL DEFAULT 0      COMMENT '逻辑删除：0-未删 1-已删',
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_relic_no` (`relic_no`),
  KEY `idx_dynasty` (`dynasty_id`),
  KEY `idx_category` (`category_id`),
  KEY `idx_status_featured` (`status`, `is_featured`)
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COMMENT = '文物主表';

-- ------------------------------------------------------------
-- 3. 文物图片表（一件文物多张图）
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS `relic_image` (
  `id`       bigint       NOT NULL AUTO_INCREMENT COMMENT '主键',
  `relic_id` bigint       NOT NULL                COMMENT '文物 ID',
  `url`      varchar(255) NOT NULL                COMMENT '图片路径',
  `caption`  varchar(100) NULL                    COMMENT '图片说明，如 正面 / 纹饰细节',
  `sort_no`  int          NOT NULL DEFAULT 0      COMMENT '排序号，0 为封面',
  PRIMARY KEY (`id`),
  KEY `idx_relic` (`relic_id`)
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COMMENT = '文物图片';

-- ------------------------------------------------------------
-- 4. 文物主色表（对应参考产品详情页的色块）
-- 单独建表而不是用逗号字符串，是为了以后支持"按颜色找文物"
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS `relic_color` (
  `id`         bigint      NOT NULL AUTO_INCREMENT COMMENT '主键',
  `relic_id`   bigint      NOT NULL                COMMENT '文物 ID',
  `color_hex`  char(7)     NOT NULL                COMMENT '色值，如 #A8B5A0',
  `color_name` varchar(30) NULL                    COMMENT '颜色名，如 青灰',
  `sort_no`    int         NOT NULL DEFAULT 0      COMMENT '排序号',
  PRIMARY KEY (`id`),
  KEY `idx_relic` (`relic_id`)
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COMMENT = '文物主色';

-- ------------------------------------------------------------
-- 5. 后台管理员表
-- password 存 BCrypt 密文，不存明文
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS `sys_admin` (
  `id`          bigint       NOT NULL AUTO_INCREMENT COMMENT '主键',
  `username`    varchar(50)  NOT NULL                COMMENT '登录名',
  `password`    varchar(100) NOT NULL                COMMENT 'BCrypt 加密后的密码',
  `nickname`    varchar(50)  NULL                    COMMENT '昵称',
  `status`      tinyint      NOT NULL DEFAULT 1      COMMENT '1-启用 0-禁用',
  `create_time` datetime     NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_username` (`username`)
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COMMENT = '后台管理员';






