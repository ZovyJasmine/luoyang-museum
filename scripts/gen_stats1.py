B = r"D:\毕业设计\backend\src\main\java\com\luoyang\museum"
NL = chr(10)

# 1) RelicMapper 加统计查询
p = B + r"\mapper\RelicMapper.java"
s = open(p, encoding="utf-8").read()
if "selectTopRelics" not in s:
    s = s.replace("import org.apache.ibatis.annotations.Param;",
                  "import org.apache.ibatis.annotations.Param;" + NL + "import org.apache.ibatis.annotations.Select;" + NL + "import org.apache.ibatis.annotations.Update;", 1)
    methods = (NL +
        "    /** 后台看板：浏览量 Top10 */" + NL +
        "    @Select(\"SELECT r.name AS name, r.view_count AS value FROM relic r WHERE r.deleted = 0 ORDER BY r.view_count DESC, r.id ASC LIMIT 10\")" + NL +
        "    List<java.util.Map<String, Object>> selectTopRelics();" + NL + NL +
        "    /** 后台看板：分类分布 */" + NL +
        "    @Select(\"SELECT c.name AS name, COUNT(*) AS value FROM relic r JOIN relic_category c ON c.id = r.category_id WHERE r.deleted = 0 GROUP BY c.name ORDER BY value DESC\")" + NL +
        "    List<java.util.Map<String, Object>> selectCategoryDist();" + NL + NL +
        "    /** 后台看板：出土地分布 Top10 */" + NL +
        "    @Select(\"SELECT s.name AS name, COUNT(*) AS value FROM relic r JOIN relic_site s ON s.id = r.site_id WHERE r.deleted = 0 GROUP BY s.name ORDER BY value DESC, s.sort_no ASC LIMIT 10\")" + NL +
        "    List<java.util.Map<String, Object>> selectSiteDist();" + NL + NL +
        "    /** 后台看板：近 7 天访问趋势 */" + NL +
        "    @Select(\"SELECT DATE_FORMAT(stat_date, '%m-%d') AS name, SUM(visit_count) AS value FROM visit_log WHERE stat_date >= DATE_SUB(CURDATE(), INTERVAL 6 DAY) GROUP BY stat_date ORDER BY stat_date\")" + NL +
        "    List<java.util.Map<String, Object>> selectVisitTrend();" + NL + NL +
        "    /** 记录一次详情访问（按天累加） */" + NL +
        "    @Update(\"INSERT INTO visit_log (stat_date, relic_id, visit_count) VALUES (CURDATE(), #{id}, 1) ON DUPLICATE KEY UPDATE visit_count = visit_count + 1\")" + NL +
        "    int recordVisit(@Param(\"id\") Long id);" + NL + NL)
    marker = "    /** 浏览量 +1，用数据库自增避免并发覆盖 */"
    assert marker in s
    s = s.replace(marker, methods + marker, 1)
    open(p, "w", encoding="utf-8", newline="").write(s)
    print("RelicMapper 已加统计查询")

# 2) detail() 记录访问
p = B + r"\service\impl\RelicServiceImpl.java"
s = open(p, encoding="utf-8").read()
if "recordVisit" not in s:
    s = s.replace("        relicMapper.incrementViewCount(id);",
                  "        relicMapper.incrementViewCount(id);" + NL + "        relicMapper.recordVisit(id);", 1)
    open(p, "w", encoding="utf-8", newline="").write(s)
    print("detail() 已记录每日访问")