lines = []
lines.append("-- 增量脚本 20：「其他」兜底分类排序放到最后")
lines.append("")
lines.append("USE `luoyang_museum`;")
lines.append("")
lines.append("UPDATE `relic_category` SET `sort_no` = 999 WHERE `id` IN (121, 122);")
open(r"D:\毕业设计\backend\src\main\resources\db\migration-20-other-last.sql", "w", encoding="utf-8", newline="").write(chr(10).join(lines) + chr(10))
print("migration-20 已生成")