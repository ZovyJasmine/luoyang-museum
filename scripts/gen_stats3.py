B = r"D:\毕业设计\backend\src\main\java\com\luoyang\museum"
NL = chr(10)

# Mapper 加总浏览量
p = B + r"\mapper\RelicMapper.java"
s = open(p, encoding="utf-8").read()
if "selectTotalViews" not in s:
    s = s.replace("    /** 后台看板：浏览量 Top10 */",
                  "    /** 后台看板：总浏览量 */" + NL +
                  "    @Select(\"SELECT COALESCE(SUM(view_count), 0) FROM relic WHERE deleted = 0\")" + NL +
                  "    Long selectTotalViews();" + NL + NL +
                  "    /** 后台看板：浏览量 Top10 */", 1)
    open(p, "w", encoding="utf-8", newline="").write(s)
    print("Mapper 已加 selectTotalViews")

# Controller 用总浏览量 + 空条件
p = B + r"\controller\AdminStatsController.java"
s = open(p, encoding="utf-8").read()
s = s.replace("""        Long totalViews = 0L;
        for (Map<String, Object> row : relicMapper.selectTopRelics()) {
            Object v = row.get("value");
            if (v instanceof Number) {
                totalViews += ((Number) v).longValue();
            }
        }
        data.put("totalViews", totalViews);""",
"        data.put(\"totalViews\", relicMapper.selectTotalViews());")
s = s.replace('userMapper.selectCount(null)', 'userMapper.selectCount(Wrappers.<SysUser>lambdaQuery())')
s = s.replace('favoriteMapper.selectCount(null)', 'favoriteMapper.selectCount(Wrappers.<UserFavorite>lambdaQuery())')
open(p, "w", encoding="utf-8", newline="").write(s)
print("Controller 已改用总浏览量")