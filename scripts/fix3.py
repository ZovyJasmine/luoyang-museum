# 1) VO 加 provenance
p = r"D:\毕业设计\backend\src\main\java\com\luoyang\museum\vo\RelicListVO.java"
s = open(p, encoding="utf-8").read()
if "provenance" not in s:
    s = s.replace('    @Schema(description = "出土地 ID，地图功能使用")',
                  '    @Schema(description = "出土地 / 来源")\n    private String provenance;\n\n    @Schema(description = "出土地 ID，地图功能使用")', 1)
    open(p, "w", encoding="utf-8", newline="").write(s)
    print("RelicListVO 已加 provenance")

# 2) SQL 列表字段加 provenance
p = r"D:\毕业设计\backend\src\main\resources\mapper\RelicMapper.xml"
s = open(p, encoding="utf-8").read()
old = "        r.id, r.name, r.relic_no, r.summary, r.cover_url, r.view_count,\n        r.level, r.site_id,"
new = "        r.id, r.name, r.relic_no, r.summary, r.cover_url, r.view_count,\n        r.level, r.site_id, r.provenance,"
if old in s:
    s = s.replace(old, new, 1)
    open(p, "w", encoding="utf-8", newline="").write(s)
    print("RelicMapper.xml listColumns 已加 provenance")
else:
    print("未匹配，检查 XML")