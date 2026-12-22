-- 增量脚本 20：「其他」兜底分类排序放到最后

USE `luoyang_museum`;

UPDATE `relic_category` SET `sort_no` = 999 WHERE `id` IN (121, 122);
