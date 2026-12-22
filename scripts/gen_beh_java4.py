B = r"D:\毕业设计\backend\src\main\java\com\luoyang\museum"
NL = chr(10)

p = B + r"\vo\RelicListVO.java"
s = open(p, encoding="utf-8").read()
if "private Long categoryId;" not in s:
    s = s.replace("    @Schema(description = \"出土地 ID，地图功能使用\")",
                  "    @Schema(description = \"分类 ID，推荐排序使用\")" + NL +
                  "    private Long categoryId;" + NL + NL +
                  "    @Schema(description = \"朝代 ID\")" + NL +
                  "    private Long dynastyId;" + NL + NL +
                  "    @Schema(description = \"出土地 ID，地图功能使用\")", 1)
    open(p, "w", encoding="utf-8", newline="").write(s)
    print("RelicListVO 已加 categoryId/dynastyId")

p = r"D:\毕业设计\backend\src\main\resources\mapper\RelicMapper.xml"
s = open(p, encoding="utf-8").read()
old = "        r.level, r.site_id, r.provenance,"
new = "        r.level, r.site_id, r.provenance, r.category_id, r.dynasty_id,"
assert old in s
s = s.replace(old, new, 1)
open(p, "w", encoding="utf-8", newline="").write(s)
print("listColumns 已加 category_id/dynasty_id")