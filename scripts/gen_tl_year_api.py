B = r"D:\毕业设计\backend\src\main\java\com\luoyang\museum"
NL = chr(10)

p = B + r"\vo\RelicListVO.java"
s = open(p, encoding="utf-8").read()
if "unearthedYear" not in s:
    s = s.replace("    @Schema(description = \"出土地 / 来源\")",
                  "    @Schema(description = \"出土年份\")\n    private String unearthedYear;\n\n    @Schema(description = \"出土地 / 来源\")", 1)
    open(p, "w", encoding="utf-8", newline="").write(s)
    print("RelicListVO 已加 unearthedYear")

p = r"D:\毕业设计\backend\src\main\resources\mapper\RelicMapper.xml"
s = open(p, encoding="utf-8").read()
old = "        r.level, r.site_id, r.provenance, r.category_id, r.dynasty_id,"
new = "        r.level, r.site_id, r.provenance, r.category_id, r.dynasty_id, r.unearthed_year,"
assert old in s
s = s.replace(old, new, 1)
open(p, "w", encoding="utf-8", newline="").write(s)
print("listColumns 已加 unearthed_year")